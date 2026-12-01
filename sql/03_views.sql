-- =============================================================================
-- Dental Clinic Management System: views
--     mysql -u root -p dental_clinic < sql/03_views.sql
-- =============================================================================

-- Visit history per patient.
CREATE OR REPLACE VIEW PatientVisits AS
SELECT p.PatientID,
       p.FullName AS PatientName,
       mr.NumberOfVisits,
       mr.Reason
FROM Patient AS p
JOIN MedicalRecord AS mr ON mr.PatientID = p.PatientID;

-- Which patients each dentist is responsible for.
CREATE OR REPLACE VIEW DentistPatients AS
SELECT d.DentistID,
       d.FullName AS DentistName,
       p.PatientID,
       p.FullName AS PatientName
FROM Dentist AS d
JOIN PatientDentist AS pd ON pd.DentistID = d.DentistID
JOIN Patient AS p         ON p.PatientID  = pd.PatientID;

-- Appointments with readable names (used by the desktop application).
CREATE OR REPLACE VIEW AppointmentDetails AS
SELECT a.AppointmentID,
       a.AppointmentDate,
       a.AppointmentTime,
       a.Status,
       a.PatientID,
       p.FullName  AS PatientName,
       a.DentistID,
       d.FullName  AS DentistName,
       a.ReceptionistID,
       s.FullName  AS ReceptionistName
FROM Appointment AS a
JOIN Patient AS p      ON p.PatientID      = a.PatientID
JOIN Dentist AS d      ON d.DentistID      = a.DentistID
JOIN Receptionist AS r ON r.ReceptionistID = a.ReceptionistID
JOIN Staff AS s        ON s.StaffID        = r.StaffID;
