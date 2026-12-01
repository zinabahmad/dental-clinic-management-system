"""Smoke test: build the real Tkinter window against the test database.

Skipped automatically when no display is available (e.g. plain CI runners);
run under a virtual display with:  xvfb-run python -m pytest
"""

from __future__ import annotations

import pytest

tk = pytest.importorskip("tkinter")

from app.gui import DentalApp, RecordForm  # noqa: E402
from app.tables import TABLES  # noqa: E402


@pytest.fixture
def app(fresh_db):
    try:
        window = DentalApp(fresh_db)
    except tk.TclError as exc:
        pytest.skip(f"No display available: {exc}")
    window.withdraw()
    yield window
    window.destroy()


def test_every_table_screen_lists_database_rows(app):
    for name in TABLES:
        app.show_table(name)
        app.update_idletasks()
        assert len(app.tree.get_children()) == len(app.db.list_rows(TABLES[name]))


def test_search_filters_rows(app):
    app.show_table("Patient", "Riyadh")
    assert len(app.tree.get_children()) == 2


def test_edit_form_saves_to_database(app):
    app.show_table("Treatment")
    form = RecordForm(app, TABLES["Treatment"], 1, app.db.get_row(TABLES["Treatment"], 1))
    entry = form.inputs["DurationMinutes"]
    entry.delete(0, tk.END)
    entry.insert(0, "35")
    form._save()
    assert app.db.get_row(TABLES["Treatment"], 1)["DurationMinutes"] == 35
    assert app.tree.selection() == ("1",)


def test_add_appointment_form_uses_lookups(app):
    app.show_table("Appointment")
    form = RecordForm(app, TABLES["Appointment"])
    for column in ("PatientID", "DentistID", "ReceptionistID"):
        combo = form.inputs[column]
        combo.set(combo["values"][0])
    form.inputs["AppointmentDate"].insert(0, "2025-03-01")
    form.inputs["AppointmentTime"].insert(0, "10:15")
    form._save()
    assert len(app.tree.get_children()) == 7
