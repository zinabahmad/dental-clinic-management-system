"""Tests for the data-access layer used by the GUI (real MySQL operations)."""

from __future__ import annotations

from datetime import date, time

import pytest

from app.db import DatabaseOperationError
from app.tables import TABLES, ValidationError, as_form_text, clean

PATIENT = TABLES["Patient"]
APPOINTMENT = TABLES["Appointment"]


def test_list_rows_for_every_gui_table(fresh_db):
    for spec in TABLES.values():
        rows = fresh_db.list_rows(spec)
        assert rows, spec.name
        assert set(rows[0]) == {column for column, _ in spec.list_columns}


def test_search_matches_any_column(fresh_db):
    names = [row["FullName"] for row in fresh_db.list_rows(PATIENT, "riyadh")]
    assert sorted(names) == ["Huda Salem", "Lama Faisal"]
    appointments = fresh_db.list_rows(APPOINTMENT, "Nabil")
    assert [row["AppointmentID"] for row in appointments] == [500]


def test_search_treats_wildcards_and_quotes_as_text(fresh_db):
    assert fresh_db.list_rows(PATIENT, "%") == []
    assert fresh_db.list_rows(PATIENT, "_") == []
    assert fresh_db.list_rows(PATIENT, "' OR '1'='1") == []
    assert fresh_db.scalar("SELECT COUNT(*) FROM Patient") == 6


def test_insert_update_delete_round_trip(fresh_db):
    values = clean(PATIENT, {"FullName": "Test Patient", "Phone": "0500000000",
                             "Address": "Abha"})
    new_id = fresh_db.insert(PATIENT, values)
    assert new_id > 15  # AUTO_INCREMENT continues after the sample data
    assert fresh_db.get_row(PATIENT, new_id)["FullName"] == "Test Patient"

    values["Address"] = "Tabuk"
    assert fresh_db.update(PATIENT, new_id, values)
    assert fresh_db.get_row(PATIENT, new_id)["Address"] == "Tabuk"

    assert fresh_db.delete(PATIENT, new_id)
    assert fresh_db.get_row(PATIENT, new_id) is None


def test_values_are_stored_verbatim_not_executed(fresh_db):
    name = "Robert'); DROP TABLE Patient;--"
    new_id = fresh_db.insert(PATIENT, {"FullName": name, "Phone": "1", "Address": "x"})
    assert fresh_db.get_row(PATIENT, new_id)["FullName"] == name
    assert fresh_db.scalar("SELECT COUNT(*) FROM Patient") == 7


def test_create_appointment_through_form_values(fresh_db):
    raw = {"PatientID": "11", "DentistID": "205", "ReceptionistID": "101",
           "AppointmentDate": "2025-01-15", "AppointmentTime": "13:30", "Status": "Pending"}
    new_id = fresh_db.insert(APPOINTMENT, clean(APPOINTMENT, raw))
    row = fresh_db.get_row(APPOINTMENT, new_id)
    assert row["AppointmentDate"] == date(2025, 1, 15)
    assert as_form_text(row["AppointmentTime"]) == "13:30"
    listed = [r for r in fresh_db.list_rows(APPOINTMENT) if r["AppointmentID"] == new_id]
    assert listed[0]["DentistName"] == "Dr. Samer Abdul"


def test_deleting_referenced_dentist_gives_friendly_error(fresh_db):
    with pytest.raises(DatabaseOperationError) as info:
        fresh_db.delete(TABLES["Dentist"], 200)
    assert "cannot be deleted" in str(info.value)
    assert fresh_db.get_row(TABLES["Dentist"], 200) is not None


def test_failed_write_is_rolled_back_and_connection_still_usable(fresh_db):
    with pytest.raises(DatabaseOperationError):
        fresh_db.delete(PATIENT, 10)
    assert len(fresh_db.list_rows(PATIENT)) == 6


def test_lookups_return_id_label_pairs(fresh_db):
    receptionists = dict(fresh_db.lookup("receptionist"))
    assert receptionists[100] == "Raghad Saleh"
    assert dict(fresh_db.lookup("dentist"))[200] == "Dr. Nabil Ahmed (Orthodontist)"


def test_dashboard_counts(fresh_db):
    assert fresh_db.dashboard_counts() == {
        "Patients": 6, "Dentists": 6, "Pending": 2, "Treatments": 6}


@pytest.mark.parametrize("raw, message", [
    ({"Name": "", "DurationMinutes": "30"}, "Name is required"),
    ({"Name": "Polish", "DurationMinutes": "abc"}, "whole number"),
    ({"Name": "Polish", "DurationMinutes": "0"}, "at least 1"),
    ({"Name": "x" * 101, "DurationMinutes": "30"}, "at most 100"),
])
def test_form_validation(raw, message):
    with pytest.raises(ValidationError, match=message):
        clean(TABLES["Treatment"], raw)


def test_date_time_and_enum_validation():
    raw = {"PatientID": "10", "DentistID": "200", "ReceptionistID": "100",
           "AppointmentDate": "2025-02-30", "AppointmentTime": "25:00", "Status": "Maybe"}
    with pytest.raises(ValidationError) as info:
        clean(APPOINTMENT, raw)
    text = str(info.value)
    assert "valid date" in text and "valid time" in text and "one of" in text
    raw.update(AppointmentDate="2025-02-28", AppointmentTime="09:05", Status="Done")
    values = clean(APPOINTMENT, raw)
    assert values["AppointmentTime"] == time(9, 5)


def test_connection_failure_is_reported_clearly(test_config):
    from app.db import Database

    db = Database(test_config.with_database("dental_clinic_missing_db"))
    with pytest.raises(DatabaseOperationError, match="Could not connect"):
        db.connect()
