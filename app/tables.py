"""Declarative description of the tables the desktop app manages.

SQL identifiers (table and column names) cannot be sent as query parameters,
so every identifier used to build SQL comes from the static specs below and is
validated against a strict pattern. User input only ever travels as a
parameter value.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, time

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_ORDER_TERM = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*( (ASC|DESC))?$")


class ValidationError(ValueError):
    """Raised when form input cannot be stored."""


@dataclass(frozen=True)
class Field:
    column: str
    label: str
    kind: str = "text"  # text | int | enum | date | time | lookup
    max_length: int | None = None
    choices: tuple[str, ...] = ()
    lookup: str | None = None  # key in LOOKUPS for kind == "lookup"
    min_value: int | None = None
    hint: str = ""


@dataclass(frozen=True)
class TableSpec:
    name: str  # label shown in the GUI
    table: str  # base table that is inserted into / updated / deleted from
    primary_key: str
    fields: tuple[Field, ...]  # editable columns (primary key is generated)
    list_source: str  # table or view used for listing and searching
    list_columns: tuple[tuple[str, str], ...]  # (column, heading)
    order_by: str

    def __post_init__(self) -> None:
        identifiers = [self.table, self.primary_key, self.list_source]
        identifiers += [f.column for f in self.fields]
        identifiers += [column for column, _ in self.list_columns]
        for identifier in identifiers:
            if not _IDENTIFIER.match(identifier):
                raise ValueError(f"Unsafe SQL identifier: {identifier!r}")
        for term in self.order_by.split(","):
            if not _ORDER_TERM.match(term.strip()):
                raise ValueError(f"Unsafe ORDER BY term: {term!r}")
        if self.list_columns[0][0] != self.primary_key:
            raise ValueError("The first list column must be the primary key")

    @property
    def columns(self) -> list[str]:
        return [f.column for f in self.fields]


# Options for foreign-key drop-downs: each query returns (id, label) rows.
LOOKUPS: dict[str, str] = {
    "patient": "SELECT PatientID, FullName FROM Patient ORDER BY FullName",
    "dentist": (
        "SELECT DentistID, CONCAT(FullName, ' (', Specialty, ')') "
        "FROM Dentist ORDER BY FullName"
    ),
    "receptionist": (
        "SELECT r.ReceptionistID, s.FullName FROM Receptionist AS r "
        "JOIN Staff AS s ON s.StaffID = r.StaffID ORDER BY s.FullName"
    ),
}

SENIORITY = ("Junior", "Senior", "Consultant")
GENDERS = ("Female", "Male")
STATUSES = ("Pending", "Done", "Cancelled")

TABLES: dict[str, TableSpec] = {
    spec.name: spec
    for spec in (
        TableSpec(
            name="Dentist",
            table="Dentist",
            primary_key="DentistID",
            fields=(
                Field("FullName", "Full name", max_length=100),
                Field("Specialty", "Specialty", max_length=100),
                Field("Seniority", "Seniority", kind="enum", choices=SENIORITY),
            ),
            list_source="Dentist",
            list_columns=(
                ("DentistID", "ID"),
                ("FullName", "Full name"),
                ("Specialty", "Specialty"),
                ("Seniority", "Seniority"),
            ),
            order_by="FullName",
        ),
        TableSpec(
            name="Patient",
            table="Patient",
            primary_key="PatientID",
            fields=(
                Field("FullName", "Full name", max_length=100),
                Field("Phone", "Phone", max_length=20),
                Field("Address", "Address", max_length=200),
            ),
            list_source="Patient",
            list_columns=(
                ("PatientID", "ID"),
                ("FullName", "Full name"),
                ("Phone", "Phone"),
                ("Address", "Address"),
            ),
            order_by="FullName",
        ),
        TableSpec(
            name="Staff",
            table="Staff",
            primary_key="StaffID",
            fields=(
                Field("FullName", "Full name", max_length=100),
                Field("Position", "Position", max_length=50),
                Field("Gender", "Gender", kind="enum", choices=GENDERS),
            ),
            list_source="Staff",
            list_columns=(
                ("StaffID", "ID"),
                ("FullName", "Full name"),
                ("Position", "Position"),
                ("Gender", "Gender"),
            ),
            order_by="StaffID",
        ),
        TableSpec(
            name="Appointment",
            table="Appointment",
            primary_key="AppointmentID",
            fields=(
                Field("PatientID", "Patient", kind="lookup", lookup="patient"),
                Field("DentistID", "Dentist", kind="lookup", lookup="dentist"),
                Field(
                    "ReceptionistID", "Receptionist", kind="lookup", lookup="receptionist"
                ),
                Field("AppointmentDate", "Date", kind="date", hint="YYYY-MM-DD"),
                Field("AppointmentTime", "Time", kind="time", hint="HH:MM"),
                Field("Status", "Status", kind="enum", choices=STATUSES),
            ),
            list_source="AppointmentDetails",
            list_columns=(
                ("AppointmentID", "ID"),
                ("AppointmentDate", "Date"),
                ("AppointmentTime", "Time"),
                ("PatientName", "Patient"),
                ("DentistName", "Dentist"),
                ("ReceptionistName", "Receptionist"),
                ("Status", "Status"),
            ),
            order_by="AppointmentDate DESC, AppointmentTime DESC",
        ),
        TableSpec(
            name="Treatment",
            table="Treatment",
            primary_key="TreatmentID",
            fields=(
                Field("Name", "Name", max_length=100),
                Field(
                    "DurationMinutes", "Duration (min)", kind="int", min_value=1
                ),
            ),
            list_source="Treatment",
            list_columns=(
                ("TreatmentID", "ID"),
                ("Name", "Name"),
                ("DurationMinutes", "Duration (min)"),
            ),
            order_by="TreatmentID",
        ),
    )
}


def _convert(field: Field, text: str) -> object:
    if field.kind == "text":
        if field.max_length is not None and len(text) > field.max_length:
            raise ValueError(f"must be at most {field.max_length} characters")
        return text
    if field.kind in ("int", "lookup"):
        try:
            number = int(text)
        except ValueError:
            raise ValueError("must be a whole number") from None
        if field.min_value is not None and number < field.min_value:
            raise ValueError(f"must be at least {field.min_value}")
        return number
    if field.kind == "enum":
        if text not in field.choices:
            raise ValueError(f"must be one of: {', '.join(field.choices)}")
        return text
    if field.kind == "date":
        try:
            return date.fromisoformat(text)
        except ValueError:
            raise ValueError("must be a valid date in YYYY-MM-DD format") from None
    if field.kind == "time":
        for fmt in ("%H:%M", "%H:%M:%S"):
            try:
                return datetime.strptime(text, fmt).time()
            except ValueError:
                continue
        raise ValueError("must be a valid time in HH:MM format")
    raise ValueError(f"unsupported field type {field.kind!r}")  # pragma: no cover


def clean(spec: TableSpec, raw: dict[str, str]) -> dict[str, object]:
    """Validate raw form text and convert it to Python values for MySQL.

    Every field is required. All problems are reported together.
    """
    values: dict[str, object] = {}
    errors: list[str] = []
    for field in spec.fields:
        text = (raw.get(field.column) or "").strip()
        if not text:
            errors.append(f"{field.label} is required.")
            continue
        try:
            values[field.column] = _convert(field, text)
        except ValueError as exc:
            errors.append(f"{field.label} {exc}.")
    if errors:
        raise ValidationError("\n".join(errors))
    return values


def as_form_text(value: object) -> str:
    """Format a database value for display in the GUI."""
    if value is None:
        return ""
    if isinstance(value, time):
        return value.strftime("%H:%M")
    if hasattr(value, "total_seconds"):  # MySQL TIME arrives as timedelta
        minutes = int(value.total_seconds()) // 60
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    if isinstance(value, date):
        return value.isoformat()
    return str(value)
