-- =============================================================================
-- Dental Clinic Management System: schema (MySQL 8 / MariaDB 10.6+)
--
-- Run against an existing, selected database, for example:
--     mysql -u root -p dental_clinic < sql/01_schema.sql
-- or let `python -m app.setup_db` create the database and run every script.
--
-- This script is rerunnable: it DROPS and recreates every project table and
-- view, so any data stored in them is deleted.
-- =============================================================================

SET FOREIGN_KEY_CHECKS = 0;

DROP VIEW IF EXISTS AppointmentDetails, PatientVisits, DentistPatients;

DROP TABLE IF EXISTS
    ReceptionistClinic,
    ReceptionistPatient,
    Appointment,
    MedicalRecord,
    PatientMedicine,
    Medicine,
    PatientTreatment,
    Treatment,
    PatientDentist,
    Dentist,
    Patient,
    StaffClinic,
    Clinic,
    Receptionist,
    Staff;

SET FOREIGN_KEY_CHECKS = 1;

-- -----------------------------------------------------------------------------
-- People and places
-- -----------------------------------------------------------------------------

CREATE TABLE Staff (
    StaffID     INT          NOT NULL AUTO_INCREMENT,
    FullName    VARCHAR(100) NOT NULL,
    Position    VARCHAR(50)  NOT NULL,
    Gender      ENUM('Female', 'Male') NOT NULL,
    PRIMARY KEY (StaffID)
);

-- A receptionist IS-A staff member (1:1). Name and gender live in Staff only,
-- so they are not duplicated here (3NF).
CREATE TABLE Receptionist (
    ReceptionistID INT         NOT NULL AUTO_INCREMENT,
    StaffID        INT         NOT NULL,
    Phone          VARCHAR(20) NOT NULL,
    PRIMARY KEY (ReceptionistID),
    UNIQUE KEY uq_receptionist_staff (StaffID),
    CONSTRAINT fk_receptionist_staff
        FOREIGN KEY (StaffID) REFERENCES Staff (StaffID) ON DELETE CASCADE
);

CREATE TABLE Clinic (
    ClinicID INT          NOT NULL AUTO_INCREMENT,
    Name     VARCHAR(100) NOT NULL,
    Location VARCHAR(100) NOT NULL,
    PRIMARY KEY (ClinicID)
);

CREATE TABLE Patient (
    PatientID INT          NOT NULL AUTO_INCREMENT,
    FullName  VARCHAR(100) NOT NULL,
    Phone     VARCHAR(20)  NOT NULL,
    Address   VARCHAR(200) NOT NULL,
    PRIMARY KEY (PatientID)
);

-- `Seniority` replaces the original `Raank` column (RANK is a reserved word in
-- MySQL 8). As an ENUM it sorts by rank order, not alphabetically.
CREATE TABLE Dentist (
    DentistID INT          NOT NULL AUTO_INCREMENT,
    FullName  VARCHAR(100) NOT NULL,
    Specialty VARCHAR(100) NOT NULL,
    Seniority ENUM('Junior', 'Senior', 'Consultant') NOT NULL,
    PRIMARY KEY (DentistID)
);

CREATE TABLE Treatment (
    TreatmentID     INT          NOT NULL AUTO_INCREMENT,
    Name            VARCHAR(100) NOT NULL,
    DurationMinutes INT          NOT NULL,
    PRIMARY KEY (TreatmentID),
    UNIQUE KEY uq_treatment_name (Name),
    CONSTRAINT chk_treatment_duration CHECK (DurationMinutes > 0)
);

-- Medicine is a catalogue; which patient receives it is stored in
-- PatientMedicine, so one medicine can be prescribed to many patients.
CREATE TABLE Medicine (
    MedicineID INT           NOT NULL AUTO_INCREMENT,
    Code       VARCHAR(20)   NOT NULL,
    Price      DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (MedicineID),
    UNIQUE KEY uq_medicine_code (Code),
    CONSTRAINT chk_medicine_price CHECK (Price >= 0)
);

-- -----------------------------------------------------------------------------
-- Many-to-many relationships
-- -----------------------------------------------------------------------------

CREATE TABLE StaffClinic (
    StaffID  INT NOT NULL,
    ClinicID INT NOT NULL,
    PRIMARY KEY (StaffID, ClinicID),
    CONSTRAINT fk_staffclinic_staff
        FOREIGN KEY (StaffID)  REFERENCES Staff (StaffID)   ON DELETE CASCADE,
    CONSTRAINT fk_staffclinic_clinic
        FOREIGN KEY (ClinicID) REFERENCES Clinic (ClinicID) ON DELETE CASCADE
);

CREATE TABLE ReceptionistClinic (
    ReceptionistID INT NOT NULL,
    ClinicID       INT NOT NULL,
    PRIMARY KEY (ReceptionistID, ClinicID),
    CONSTRAINT fk_recclinic_receptionist
        FOREIGN KEY (ReceptionistID) REFERENCES Receptionist (ReceptionistID) ON DELETE CASCADE,
    CONSTRAINT fk_recclinic_clinic
        FOREIGN KEY (ClinicID)       REFERENCES Clinic (ClinicID)             ON DELETE CASCADE
);

CREATE TABLE PatientDentist (
    PatientID INT NOT NULL,
    DentistID INT NOT NULL,
    PRIMARY KEY (PatientID, DentistID),
    CONSTRAINT fk_patientdentist_patient
        FOREIGN KEY (PatientID) REFERENCES Patient (PatientID) ON DELETE CASCADE,
    CONSTRAINT fk_patientdentist_dentist
        FOREIGN KEY (DentistID) REFERENCES Dentist (DentistID) ON DELETE CASCADE
);

CREATE TABLE PatientTreatment (
    PatientID   INT NOT NULL,
    TreatmentID INT NOT NULL,
    PRIMARY KEY (PatientID, TreatmentID),
    CONSTRAINT fk_patienttreatment_patient
        FOREIGN KEY (PatientID)   REFERENCES Patient (PatientID)     ON DELETE CASCADE,
    CONSTRAINT fk_patienttreatment_treatment
        FOREIGN KEY (TreatmentID) REFERENCES Treatment (TreatmentID) ON DELETE CASCADE
);

-- Prescriptions. A medicine that has been prescribed cannot be removed from
-- the catalogue (RESTRICT).
CREATE TABLE PatientMedicine (
    PatientID  INT NOT NULL,
    MedicineID INT NOT NULL,
    Quantity   INT NOT NULL,
    PRIMARY KEY (PatientID, MedicineID),
    CONSTRAINT chk_patientmedicine_quantity CHECK (Quantity > 0),
    CONSTRAINT fk_patientmedicine_patient
        FOREIGN KEY (PatientID)  REFERENCES Patient (PatientID)   ON DELETE CASCADE,
    CONSTRAINT fk_patientmedicine_medicine
        FOREIGN KEY (MedicineID) REFERENCES Medicine (MedicineID) ON DELETE RESTRICT
);

CREATE TABLE ReceptionistPatient (
    ReceptionistID INT NOT NULL,
    PatientID      INT NOT NULL,
    PRIMARY KEY (ReceptionistID, PatientID),
    CONSTRAINT fk_recpatient_receptionist
        FOREIGN KEY (ReceptionistID) REFERENCES Receptionist (ReceptionistID) ON DELETE CASCADE,
    CONSTRAINT fk_recpatient_patient
        FOREIGN KEY (PatientID)      REFERENCES Patient (PatientID)           ON DELETE CASCADE
);

-- -----------------------------------------------------------------------------
-- Clinical history and scheduling
-- -----------------------------------------------------------------------------

-- Medical records are kept even if the patient file is deleted (SET NULL).
CREATE TABLE MedicalRecord (
    RecordID       INT          NOT NULL AUTO_INCREMENT,
    PatientID      INT          NULL,
    Reason         VARCHAR(255) NOT NULL,
    NumberOfVisits INT          NOT NULL,
    PRIMARY KEY (RecordID),
    CONSTRAINT chk_medicalrecord_visits CHECK (NumberOfVisits >= 0),
    CONSTRAINT fk_medicalrecord_patient
        FOREIGN KEY (PatientID) REFERENCES Patient (PatientID) ON DELETE SET NULL
);

-- Appointments are a historical log: a patient, dentist or receptionist that
-- still has appointments cannot be deleted (RESTRICT). A dentist cannot be
-- booked twice for the same date and time.
CREATE TABLE Appointment (
    AppointmentID   INT  NOT NULL AUTO_INCREMENT,
    PatientID       INT  NOT NULL,
    DentistID       INT  NOT NULL,
    ReceptionistID  INT  NOT NULL,
    AppointmentDate DATE NOT NULL,
    AppointmentTime TIME NOT NULL,
    Status          ENUM('Pending', 'Done', 'Cancelled') NOT NULL DEFAULT 'Pending',
    PRIMARY KEY (AppointmentID),
    UNIQUE KEY uq_dentist_slot (DentistID, AppointmentDate, AppointmentTime),
    CONSTRAINT fk_appointment_patient
        FOREIGN KEY (PatientID)      REFERENCES Patient (PatientID)           ON DELETE RESTRICT,
    CONSTRAINT fk_appointment_dentist
        FOREIGN KEY (DentistID)      REFERENCES Dentist (DentistID)           ON DELETE RESTRICT,
    CONSTRAINT fk_appointment_receptionist
        FOREIGN KEY (ReceptionistID) REFERENCES Receptionist (ReceptionistID) ON DELETE RESTRICT
);
