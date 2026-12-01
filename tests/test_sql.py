"""Tests for the SQL scripts: schema, constraints, views and example queries."""

from __future__ import annotations

import pytest

from app.db import DatabaseOperationError
from app.setup_db import SQL_DIR, setup_database, split_statements

EXPECTED_TABLES = {
    "Appointment", "Clinic", "Dentist", "MedicalRecord", "Medicine", "Patient",
    "PatientDentist", "PatientMedicine", "PatientTreatment", "Receptionist",
    "ReceptionistClinic", "ReceptionistPatient", "Staff", "StaffClinic", "Treatment",
}
EXPECTED_VIEWS = {"AppointmentDetails", "DentistPatients", "PatientVisits"}


def _objects(db, kind):
    rows = db.fetch_all(
        "SELECT TABLE_NAME AS name FROM information_schema.TABLES "
        "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_TYPE = %s",
        (kind,),
    )
    return {row["name"] for row in rows}


def test_schema_creates_all_tables_and_views(fresh_db):
    assert _objects(fresh_db, "BASE TABLE") == EXPECTED_TABLES
    assert _objects(fresh_db, "VIEW") == EXPECTED_VIEWS


def test_scripts_are_rerunnable(fresh_db, test_config):
    setup_database(test_config, seed=True)  # second full run must not fail
    assert fresh_db.scalar("SELECT COUNT(*) FROM Patient") == 6
    assert fresh_db.scalar("SELECT COUNT(*) FROM Appointment") == 6


def test_sample_data_counts(fresh_db):
    expected = {"Staff": 11, "Receptionist": 6, "Clinic": 6, "Dentist": 6,
                "Treatment": 6, "Medicine": 6, "PatientMedicine": 6, "MedicalRecord": 6}
    for table, count in expected.items():
        assert fresh_db.scalar(f"SELECT COUNT(*) FROM {table}") == count, table


def test_seniority_sorts_by_rank_not_alphabetically(fresh_db):
    rows = fresh_db.fetch_all("SELECT Seniority FROM Dentist ORDER BY Seniority DESC")
    order = [row["Seniority"] for row in rows]
    assert order == ["Consultant", "Senior", "Senior", "Senior", "Junior", "Junior"]


def test_restrict_blocks_deleting_patient_with_appointments(fresh_db):
    with pytest.raises(DatabaseOperationError) as info:
        fresh_db.execute("DELETE FROM Patient WHERE PatientID = 10")
    assert "cannot be deleted" in str(info.value)


def test_medical_record_survives_patient_deletion(fresh_db):
    fresh_db.execute("DELETE FROM Appointment WHERE PatientID = 10")
    fresh_db.execute("DELETE FROM Patient WHERE PatientID = 10")
    record = fresh_db.fetch_all("SELECT PatientID FROM MedicalRecord WHERE RecordID = 1")
    assert record == [{"PatientID": None}]  # ON DELETE SET NULL
    assert fresh_db.scalar(
        "SELECT COUNT(*) FROM PatientMedicine WHERE PatientID = 10") == 0  # CASCADE


def test_prescribed_medicine_cannot_be_removed(fresh_db):
    with pytest.raises(DatabaseOperationError):
        fresh_db.execute("DELETE FROM Medicine WHERE MedicineID = 1")


def test_dentist_cannot_be_double_booked(fresh_db):
    with pytest.raises(DatabaseOperationError) as info:
        fresh_db.execute(
            "INSERT INTO Appointment (PatientID, DentistID, ReceptionistID, "
            "AppointmentDate, AppointmentTime) VALUES (11, 200, 100, '2024-11-01', '10:00')"
        )
    assert "already has an appointment" in str(info.value)


@pytest.mark.parametrize("statement", [
    "UPDATE Medicine SET Price = -1 WHERE MedicineID = 1",
    "UPDATE Treatment SET DurationMinutes = 0 WHERE TreatmentID = 1",
    "UPDATE PatientMedicine SET Quantity = 0 WHERE PatientID = 10",
])
def test_check_constraints(fresh_db, statement):
    with pytest.raises(DatabaseOperationError):
        fresh_db.execute(statement)


def test_receptionist_is_one_to_one_with_staff(fresh_db):
    with pytest.raises(DatabaseOperationError):
        fresh_db.execute("INSERT INTO Receptionist (StaffID, Phone) VALUES (3, '0500000000')")


def test_views_return_rows(fresh_db):
    assert len(fresh_db.fetch_all("SELECT * FROM PatientVisits")) == 6
    assert len(fresh_db.fetch_all("SELECT * FROM DentistPatients")) == 6
    details = fresh_db.fetch_all(
        "SELECT PatientName, DentistName, ReceptionistName FROM AppointmentDetails "
        "WHERE AppointmentID = 500")
    assert details == [{"PatientName": "Huda Salem", "DentistName": "Dr. Nabil Ahmed",
                        "ReceptionistName": "Raghad Saleh"}]


def test_every_example_query_runs(fresh_db):
    statements = split_statements((SQL_DIR / "04_queries.sql").read_text(encoding="utf-8"))
    assert len(statements) == 15
    for statement in statements:
        assert fresh_db.fetch_all(statement), statement


def test_split_statements_ignores_semicolons_in_strings_and_comments():
    sql = "-- a; comment\nSELECT 'a;b';\nSELECT \"c\\\";d\"; -- trailing;\n"
    assert split_statements(sql) == ["SELECT 'a;b'", 'SELECT "c\\";d"']
