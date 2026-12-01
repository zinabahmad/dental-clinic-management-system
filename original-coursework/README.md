# Original coursework submission (CS351)

This folder keeps the version of the project submitted for *CS351 Fundamentals
of Database Systems*. The two source files are byte-for-byte the originals and are
**not** used by the improved application in the repository root.

| File | Description |
|---|---|
| [`DentalClinic1.sql`](DentalClinic1.sql) | Schema, sample data, queries and views in one script |
| [`interfaceDB.py`](interfaceDB.py) | Tkinter interface as submitted |
| [`erd.jpg`](erd.jpg) | Conceptual entity-relationship diagram |
| [`relational-schema.jpg`](relational-schema.jpg) | Relational schema diagram from the report |
| [`screenshots/`](screenshots/) | Screenshots of the submitted interface |

The written report is not included because it contains student ID numbers.

## Known issues in this version

These are fixed in the main project. See
[Original coursework vs. improvements](../README.md#original-coursework-vs-improvements).

- `interfaceDB.py` defines `connect_db()` but never calls it. The interface works on
  in-memory Python lists, so changes are not saved to MySQL.
- The script creates `DentalClinic0`, while the interface is configured for `DentalClinic4`.
- `CREATE DATABASE` has no `IF NOT EXISTS`, so the script fails on a second run.
- `ORDER BY Raank DESC` sorts seniority alphabetically, and `AVG(DID)` averages ID numbers.
- The relational-schema diagram differs slightly from the SQL: it shows
  `Clinic.TreatmentID` and `MedicalRecord.AppointmentID`, which the script does not create.

## Screenshots

| Home | Dentist table |
|---|---|
| ![Home](screenshots/home.jpg) | ![Dentists](screenshots/dentist-table.jpg) |
| **Add record** | **Search results** |
| ![Add](screenshots/add-record.jpg) | ![Search](screenshots/search.jpg) |
