<div align="center">

# 🦷 Dental Clinic Management System

**A normalized MySQL database and a Python/Tkinter desktop client for running a multi-branch dental clinic.**

[![tests](https://github.com/zinabahmad/dental-clinic-management-system/actions/workflows/tests.yml/badge.svg)](https://github.com/zinabahmad/dental-clinic-management-system/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-0B76C9)

<img src="docs/screenshots/appointments.png" alt="Appointment records screen" width="820">

</div>

## Overview

Dental clinics juggle patients, dentists, staff, treatments, prescriptions and a
constantly changing appointment book, often across several branches. This
project models that domain as a **15-table relational database** with
explicit integrity rules, and provides a **desktop application** that clinic
staff can use to browse, search, add, edit and delete records in the live
database.

It began as my coursework project for *CS351 Fundamentals of Database Systems*
and was then refactored into a tested, reproducible project. The submitted
coursework is preserved unchanged in [`original-coursework/`](original-coursework/),
and every change made afterwards is listed in
[Original coursework vs. improvements](#original-coursework-vs-improvements).

## Features

**Database (MySQL 8)**
- 15 tables in third normal form: 7 core entities, 6 many-to-many junction tables, medical records and appointments
- Referential-integrity policies chosen per relationship:
  - `RESTRICT`: appointments are a protected history, so a patient, dentist or receptionist who has appointments cannot be deleted
  - `SET NULL`: medical records outlive a deleted patient file
  - `CASCADE`: link rows are removed together with their owner
- Business rules enforced in the schema: `CHECK` constraints (positive durations, prices and quantities), unique medicine codes, one receptionist profile per staff member, and **no double-booking** of a dentist for the same date and time
- 3 views (`AppointmentDetails`, `PatientVisits`, `DentistPatients`) and 15 example analytical queries
- Rerunnable scripts plus a cross-platform setup command (`python -m app.setup_db`)

**Desktop application (Python + Tkinter)**
- Connects to MySQL; all reads and writes go to the database
- Full **create / read / update / delete** for Dentists, Patients, Staff, Appointments and Treatments
- All values sent as **parameterized queries**. Table and column names come only from a validated, static whitelist.
- Search across all columns, with input treated as text, not SQL wildcards
- Forms with drop-downs for related records (patient, dentist, receptionist) and fixed choices (status, seniority, gender)
- Input validation (required fields, lengths, numbers, dates, times) before anything reaches the database
- Database errors translated into plain-language messages, such as *"This dentist already has an appointment at that date and time"*
- Home dashboard with live counts; configuration through environment variables / `.env`

**Quality**
- 35 automated tests (pytest) against a real MySQL server, including GUI smoke tests
- GitHub Actions workflow that runs the suite on MySQL 8.0 for every push

## Tech stack

| Layer | Technology |
|---|---|
| Database | MySQL 8.0 (also tested on MariaDB 10.11) |
| Language | Python 3.10+ |
| GUI | Tkinter / ttk |
| Driver | `mysql-connector-python` |
| Configuration | Environment variables, `python-dotenv` |
| Testing / CI | pytest, GitHub Actions, Xvfb |

## Database design

### Entity-relationship diagram

```mermaid
erDiagram
    STAFF ||--o| RECEPTIONIST : "is a"
    STAFF }o--o{ CLINIC : "works in (StaffClinic)"
    RECEPTIONIST }o--o{ CLINIC : "works in (ReceptionistClinic)"
    RECEPTIONIST }o--o{ PATIENT : "registers (ReceptionistPatient)"
    PATIENT }o--o{ DENTIST : "treated by (PatientDentist)"
    PATIENT }o--o{ TREATMENT : "receives (PatientTreatment)"
    PATIENT }o--o{ MEDICINE : "is prescribed (PatientMedicine)"
    PATIENT |o--o{ MEDICAL_RECORD : has
    PATIENT ||--o{ APPOINTMENT : attends
    DENTIST ||--o{ APPOINTMENT : handles
    RECEPTIONIST ||--o{ APPOINTMENT : schedules

    STAFF {
        int StaffID PK
        varchar FullName
        varchar Position
        enum Gender
    }
    RECEPTIONIST {
        int ReceptionistID PK
        int StaffID FK "unique"
        varchar Phone
    }
    CLINIC {
        int ClinicID PK
        varchar Name
        varchar Location
    }
    PATIENT {
        int PatientID PK
        varchar FullName
        varchar Phone
        varchar Address
    }
    DENTIST {
        int DentistID PK
        varchar FullName
        varchar Specialty
        enum Seniority "Junior | Senior | Consultant"
    }
    TREATMENT {
        int TreatmentID PK
        varchar Name "unique"
        int DurationMinutes
    }
    MEDICINE {
        int MedicineID PK
        varchar Code "unique"
        decimal Price
    }
    MEDICAL_RECORD {
        int RecordID PK
        int PatientID FK "nullable"
        varchar Reason
        int NumberOfVisits
    }
    APPOINTMENT {
        int AppointmentID PK
        int PatientID FK
        int DentistID FK
        int ReceptionistID FK
        date AppointmentDate
        time AppointmentTime
        enum Status "Pending | Done | Cancelled"
    }
```

The junction tables `StaffClinic`, `ReceptionistClinic`, `ReceptionistPatient`,
`PatientDentist`, `PatientTreatment` and `PatientMedicine` (which also stores
`Quantity`) use composite primary keys made of the two foreign keys. The
hand-drawn conceptual ERD from the coursework is kept in
[`original-coursework/erd.jpg`](original-coursework/erd.jpg).

### Relational schema and integrity rules

| Table | Primary key | Foreign keys → on delete | Other constraints |
|---|---|---|---|
| `Staff` | `StaffID` | none | `Gender` ENUM |
| `Receptionist` | `ReceptionistID` | `StaffID` → CASCADE | `StaffID` UNIQUE (1:1 "is a") |
| `Clinic` | `ClinicID` | none | |
| `Patient` | `PatientID` | none | |
| `Dentist` | `DentistID` | none | `Seniority` ENUM |
| `Treatment` | `TreatmentID` | none | `Name` UNIQUE, `DurationMinutes > 0` |
| `Medicine` | `MedicineID` | none | `Code` UNIQUE, `Price >= 0` |
| `MedicalRecord` | `RecordID` | `PatientID` → SET NULL | `NumberOfVisits >= 0` |
| `Appointment` | `AppointmentID` | `PatientID`, `DentistID`, `ReceptionistID` → RESTRICT | UNIQUE (`DentistID`, date, time) |
| `PatientMedicine` | (`PatientID`, `MedicineID`) | patient → CASCADE, medicine → RESTRICT | `Quantity > 0` |
| Other junction tables | composite | both sides → CASCADE | |

**Normalization notes.** Receptionist names live only in `Staff` (the coursework
version stored them twice). Medicines are a catalogue, and prescriptions are a
separate `PatientMedicine` relation. Previously each medicine row belonged to
exactly one patient, which duplicated codes and prices.

## Project structure

```
dental-clinic-management-system/
├── app/
│   ├── __main__.py        # `python -m app` launches the GUI
│   ├── gui.py             # Tkinter interface (screens, forms, dialogs)
│   ├── db.py              # MySQL data-access layer, parameterized queries, error translation
│   ├── tables.py          # whitelisted table specs + form validation
│   ├── config.py          # DB settings from environment variables / .env
│   └── setup_db.py        # creates the database and runs the SQL scripts
├── sql/
│   ├── 01_schema.sql      # tables and constraints (rerunnable)
│   ├── 02_seed_data.sql   # fictional sample data
│   ├── 03_views.sql
│   └── 04_queries.sql     # 15 example queries
├── tests/                 # pytest suite (SQL, data layer, GUI smoke tests)
├── docs/screenshots/
├── original-coursework/   # the submitted version, unchanged
├── .env.example
├── requirements.txt
└── requirements-dev.txt
```

## Getting started

### Prerequisites
- Python 3.10 or newer (Tkinter is included with the python.org installers; on Debian/Ubuntu install `python3-tk`)
- A running MySQL 8.0 server (MariaDB 10.6+ also works)

### 1. Clone and install

```bash
git clone https://github.com/zinabahmad/dental-clinic-management-system.git
cd dental-clinic-management-system
python -m venv .venv
```

Activate the virtual environment, using the command for your system:

```bash
source .venv/bin/activate
```

```powershell
.venv\Scripts\Activate.ps1
```

Then install the dependencies:

```bash
pip install -r requirements.txt
```

### 2. Configure the connection

Copy `.env.example` to `.env` and enter your MySQL credentials. `.env` is
git-ignored. Using a dedicated MySQL account instead of `root` is recommended:

```sql
CREATE USER 'dental_app'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT ALL PRIVILEGES ON `dental\_clinic%`.* TO 'dental_app'@'localhost';
```

### 3. Create the database

```bash
python -m app.setup_db
```

This creates `dental_clinic` if needed and runs the schema, sample-data and view
scripts. It drops and recreates the project tables, so it asks for confirmation
first. Use `--no-seed` for empty tables.

If you prefer the MySQL command-line client:

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS dental_clinic CHARACTER SET utf8mb4"
mysql -u root -p dental_clinic < sql/01_schema.sql
mysql -u root -p dental_clinic < sql/02_seed_data.sql
mysql -u root -p dental_clinic < sql/03_views.sql
```

### 4. Run the application

```bash
python -m app
```

## Sample queries

All 15 queries are in [`sql/04_queries.sql`](sql/04_queries.sql). The results
below come from the sample data.

**Dentists from most to least senior.** `Seniority` is an ENUM, so it sorts by rank,
not alphabetically:

```sql
SELECT FullName, Specialty, Seniority
FROM Dentist
ORDER BY Seniority DESC, FullName;
```

```
+--------------------+-------------------+------------+
| FullName           | Specialty         | Seniority  |
+--------------------+-------------------+------------+
| Dr. Faisal Omar    | Cosmetic Dentist  | Consultant |
| Dr. Mona Ali       | Oral Surgeon      | Senior     |
| Dr. Nabil Ahmed    | Orthodontist      | Senior     |
| Dr. Rawan Sulaiman | Endodontist       | Senior     |
| Dr. Layan Saeed    | Pediatric Dentist | Junior     |
| Dr. Samer Abdul    | General Dentist   | Junior     |
+--------------------+-------------------+------------+
```

**Prescription cost per patient** (three-table join with aggregation):

```sql
SELECT p.FullName AS Patient,
       SUM(m.Price * pm.Quantity) AS PrescriptionCost
FROM PatientMedicine AS pm
JOIN Patient AS p  ON p.PatientID  = pm.PatientID
JOIN Medicine AS m ON m.MedicineID = pm.MedicineID
GROUP BY p.PatientID, p.FullName
ORDER BY PrescriptionCost DESC;
```

```
+----------------+------------------+
| Patient        | PrescriptionCost |
+----------------+------------------+
| Maha Saad      |           240.00 |
| Sara Ali       |           120.00 |
| Huda Salem     |           100.00 |
| Aisha Sulaiman |            80.00 |
| Khaled Naser   |            60.00 |
| Lama Faisal    |            20.00 |
+----------------+------------------+
```

**Staff headcount per clinic.** The `LEFT JOIN` keeps clinics that have no staff:

```sql
SELECT c.Name AS Clinic, c.Location, COUNT(sc.StaffID) AS StaffCount
FROM Clinic AS c
LEFT JOIN StaffClinic AS sc ON sc.ClinicID = c.ClinicID
GROUP BY c.ClinicID, c.Name, c.Location
ORDER BY StaffCount DESC, Clinic;
```

```
+---------------+----------+------------+
| Clinic        | Location | StaffCount |
+---------------+----------+------------+
| Dental Care   | Riyadh   |          2 |
| Happy Teeth   | Mecca    |          1 |
| Pearl Dental  | Dammam   |          1 |
| Perfect Smile | Riyadh   |          1 |
| Smile Clinic  | Jeddah   |          1 |
| White Clinic  | Taif     |          0 |
+---------------+----------+------------+
```

## Screenshots

| Home dashboard (live counts) | Search across all columns |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Search](docs/screenshots/search.png) |
| **Edit form with related-record drop-downs** | **Database rule surfaced as a clear message** |
| ![Edit appointment](docs/screenshots/edit-appointment.png) | ![Delete blocked](docs/screenshots/delete-blocked.png) |

The last screenshot shows the `ON DELETE RESTRICT` rule: deleting a patient who
still has appointments is rejected by MySQL, and the app explains why.

## Testing

The tests run against a real MySQL server, using a separate
`dental_clinic_test` database that is dropped and recreated, so your data is
never touched.

```bash
pip install -r requirements-dev.txt
python -m pytest
```

What the suite checks:
- **SQL:** every table and view is created, scripts can be rerun, `RESTRICT` / `SET NULL` / `CASCADE` / `CHECK` / unique rules behave as designed, and all 15 example queries execute
- **Data layer:** create, read, update and delete round trips; search; lookups; friendly errors; rollback after failures; SQL-injection strings stored as plain text
- **GUI:** every screen lists the database rows; the add and edit forms write to MySQL. These tests are skipped when no display is available. On Linux, run them with `xvfb-run -a python -m pytest`.

Verified locally on MySQL 8.0.46 and MariaDB 10.11 with Python 3.12. CI runs on
MySQL 8.0.

## Original coursework vs. improvements

The version submitted for CS351 is in [`original-coursework/`](original-coursework/)
exactly as it was. Everything below was added afterwards.

| Area | Original coursework | Improved version |
|---|---|---|
| GUI ↔ database | `connect_db()` defined but never called; data held in in-memory Python lists and lost on exit | Every screen reads from and writes to MySQL |
| Operations | Add, delete, search (popup) | Add, **edit**, delete, inline search, dashboard counts |
| Query safety | n/a (no queries were run) | Parameterized values, whitelisted identifiers, escaped `LIKE` search |
| Configuration | Hard-coded `root` / empty password; app pointed at `DentalClinic4`, script created `DentalClinic0` | `.env` / environment variables, one database name |
| Scripts | One file; failed on a second run (`database exists`) | Schema / seed / views / queries split and rerunnable |
| Naming | `Raank` (workaround for reserved `RANK`), `States`, mixed `PID` / `DID` | `Seniority` ENUM, `Status` ENUM, consistent `<Entity>ID` names |
| Query logic | `ORDER BY Raank` sorted alphabetically; `AVG(DID)` had no meaning | Rank-ordered ENUM; meaningful aggregate and join queries |
| Normalization | Receptionist name duplicated from Staff; medicine rows tied to one patient | Name kept only in Staff; `PatientMedicine` prescriptions table |
| Constraints | PK / FK only | Plus `CHECK`, `UNIQUE`, double-booking prevention |
| IDs | Computed in Python as `max + 1` | `AUTO_INCREMENT` |
| Testing | Manual | 35 automated tests and CI |

## Limitations and future work

- Single-user desktop client with no login or role-based access. A real clinic system would need authentication and audit logging.
- The GUI manages the five core tables. Clinics, medicines, prescriptions and medical records are managed through SQL.
- The appointment form does not yet check clinic opening hours or treatment duration overlaps, only exact time-slot clashes.
- All sample data is fictional.

## Author

Designed and developed by **[@zinabahmad](https://github.com/zinabahmad)**: database design, SQL implementation, Python interface and documentation.
