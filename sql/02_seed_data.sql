-- =============================================================================
-- Dental Clinic Management System: sample data
--
-- Fictional demo data. Run after 01_schema.sql (which empties every table), e.g.
--     mysql -u root -p dental_clinic < sql/02_seed_data.sql
-- =============================================================================

INSERT INTO Staff (StaffID, FullName, Position, Gender) VALUES
    (1,  'Nasser Ali',   'Manager',      'Male'),
    (2,  'Layla Ahmed',  'Nurse',        'Female'),
    (3,  'Raghad Saleh', 'Receptionist', 'Female'),
    (4,  'Mona Hassan',  'Cleaner',      'Female'),
    (5,  'Ahmed Saeed',  'Assistant',    'Male'),
    (6,  'Sara Khalid',  'Nurse',        'Female'),
    (7,  'Reem Khaled',  'Receptionist', 'Female'),
    (8,  'Noura Ali',    'Receptionist', 'Female'),
    (9,  'Manar Hassan', 'Receptionist', 'Female'),
    (10, 'Hala Omar',    'Receptionist', 'Female'),
    (11, 'Arwa Mohamed', 'Receptionist', 'Female');

INSERT INTO Receptionist (ReceptionistID, StaffID, Phone) VALUES
    (100, 3,  '0551111222'),
    (101, 7,  '0509998877'),
    (102, 8,  '0593332211'),
    (103, 9,  '0587776655'),
    (104, 10, '0555647382'),
    (105, 11, '0539382711');

INSERT INTO Clinic (ClinicID, Name, Location) VALUES
    (1, 'Dental Care',   'Riyadh'),
    (2, 'Smile Clinic',  'Jeddah'),
    (3, 'Pearl Dental',  'Dammam'),
    (4, 'Perfect Smile', 'Riyadh'),
    (5, 'Happy Teeth',   'Mecca'),
    (6, 'White Clinic',  'Taif');

INSERT INTO StaffClinic (StaffID, ClinicID) VALUES
    (2, 1), (3, 1), (5, 2), (6, 3), (4, 4), (1, 5);

INSERT INTO ReceptionistClinic (ReceptionistID, ClinicID) VALUES
    (100, 1), (101, 2), (102, 3), (103, 4), (104, 5), (105, 6);

INSERT INTO Patient (PatientID, FullName, Phone, Address) VALUES
    (10, 'Huda Salem',     '0555543211', 'Riyadh'),
    (11, 'Sara Ali',       '0587654321', 'Jeddah'),
    (12, 'Maha Saad',      '0501239876', 'Dammam'),
    (13, 'Lama Faisal',    '0559873214', 'Riyadh'),
    (14, 'Khaled Naser',   '0593214786', 'Mecca'),
    (15, 'Aisha Sulaiman', '0509991122', 'Taif');

INSERT INTO Dentist (DentistID, FullName, Specialty, Seniority) VALUES
    (200, 'Dr. Nabil Ahmed',    'Orthodontist',      'Senior'),
    (201, 'Dr. Layan Saeed',    'Pediatric Dentist', 'Junior'),
    (202, 'Dr. Rawan Sulaiman', 'Endodontist',       'Senior'),
    (203, 'Dr. Faisal Omar',    'Cosmetic Dentist',  'Consultant'),
    (204, 'Dr. Mona Ali',       'Oral Surgeon',      'Senior'),
    (205, 'Dr. Samer Abdul',    'General Dentist',   'Junior');

INSERT INTO PatientDentist (PatientID, DentistID) VALUES
    (10, 200), (11, 203), (12, 202), (13, 205), (14, 201), (15, 204);

INSERT INTO Treatment (TreatmentID, Name, DurationMinutes) VALUES
    (1, 'Teeth Scaling',  30),
    (2, 'Filling',        45),
    (3, 'Root Canal',     90),
    (4, 'Braces Checkup', 20),
    (5, 'Whitening',      60),
    (6, 'Extraction',     40);

INSERT INTO PatientTreatment (PatientID, TreatmentID) VALUES
    (10, 1), (11, 5), (12, 3), (13, 2), (14, 6), (15, 4);

INSERT INTO Medicine (MedicineID, Code, Price) VALUES
    (1, 'A100',  50.00),
    (2, 'B220', 120.00),
    (3, 'C333',  80.00),
    (4, 'D444',  20.00),
    (5, 'E555',  60.00),
    (6, 'F666',  40.00);

INSERT INTO PatientMedicine (PatientID, MedicineID, Quantity) VALUES
    (10, 1, 2), (11, 2, 1), (12, 3, 3), (13, 4, 1), (14, 5, 1), (15, 6, 2);

INSERT INTO MedicalRecord (RecordID, PatientID, Reason, NumberOfVisits) VALUES
    (1, 10, 'Tooth Pain',          3),
    (2, 11, 'Gum Bleeding',        2),
    (3, 12, 'Cavity Treatment',    4),
    (4, 13, 'Whitening Follow-up', 1),
    (5, 14, 'Extraction Recovery', 2),
    (6, 15, 'Braces Adjustment',   3);

INSERT INTO ReceptionistPatient (ReceptionistID, PatientID) VALUES
    (100, 10), (101, 11), (102, 12), (103, 13), (104, 14), (105, 15);

INSERT INTO Appointment
    (AppointmentID, PatientID, DentistID, ReceptionistID, AppointmentDate, AppointmentTime, Status)
VALUES
    (500, 10, 200, 100, '2024-11-01', '10:00:00', 'Done'),
    (501, 11, 201, 101, '2024-11-02', '12:00:00', 'Pending'),
    (502, 12, 202, 102, '2024-11-03', '11:00:00', 'Cancelled'),
    (503, 13, 203, 103, '2024-11-04', '09:30:00', 'Done'),
    (504, 14, 204, 104, '2024-11-05', '15:00:00', 'Pending'),
    (505, 15, 205, 105, '2024-11-06', '16:00:00', 'Done');
