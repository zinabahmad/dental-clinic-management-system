-- =============================================================================
-- Dental Clinic Management System: example queries (read-only)
--     mysql -u root -p --table dental_clinic < sql/04_queries.sql
-- =============================================================================

-- 1. Dentists with a given specialty
SELECT DentistID, FullName, Seniority
FROM Dentist
WHERE Specialty = 'Orthodontist';

-- 2. Dentists from most to least senior (ENUM order: Consultant > Senior > Junior)
SELECT FullName, Specialty, Seniority
FROM Dentist
ORDER BY Seniority DESC, FullName;

-- 3. Number of dentists at each seniority level
SELECT Seniority, COUNT(*) AS Dentists
FROM Dentist
GROUP BY Seniority
ORDER BY Seniority DESC;

-- 4. Specialties offered
SELECT DISTINCT Specialty
FROM Dentist
ORDER BY Specialty;

-- 5. Patients in alphabetical order
SELECT PatientID, FullName, Phone, Address
FROM Patient
ORDER BY FullName;

-- 6. Pending appointments with patient and dentist names
SELECT AppointmentID, AppointmentDate, AppointmentTime, PatientName, DentistName
FROM AppointmentDetails
WHERE Status = 'Pending'
ORDER BY AppointmentDate, AppointmentTime;

-- 7. Appointments by status
SELECT Status, COUNT(*) AS Appointments
FROM Appointment
GROUP BY Status
ORDER BY Status;

-- 8. Appointment workload per dentist (dentists without appointments included)
SELECT d.FullName AS Dentist,
       COUNT(a.AppointmentID) AS TotalAppointments,
       SUM(a.Status = 'Done') AS Completed
FROM Dentist AS d
LEFT JOIN Appointment AS a ON a.DentistID = d.DentistID
GROUP BY d.DentistID, d.FullName
ORDER BY TotalAppointments DESC, Dentist;

-- 9. Most recent appointment date
SELECT MAX(AppointmentDate) AS LatestAppointment
FROM Appointment;

-- 10. Medicines priced above 50
SELECT Code, Price
FROM Medicine
WHERE Price > 50
ORDER BY Price DESC;

-- 11. Prescription cost per patient (price x quantity)
SELECT p.FullName AS Patient,
       SUM(m.Price * pm.Quantity) AS PrescriptionCost
FROM PatientMedicine AS pm
JOIN Patient AS p  ON p.PatientID  = pm.PatientID
JOIN Medicine AS m ON m.MedicineID = pm.MedicineID
GROUP BY p.PatientID, p.FullName
ORDER BY PrescriptionCost DESC;

-- 12. Treatments longer than 30 minutes
SELECT Name, DurationMinutes
FROM Treatment
WHERE DurationMinutes > 30
ORDER BY DurationMinutes DESC;

-- 13. Treatments received by each patient
SELECT p.FullName AS Patient, t.Name AS Treatment, t.DurationMinutes
FROM PatientTreatment AS pt
JOIN Patient AS p   ON p.PatientID   = pt.PatientID
JOIN Treatment AS t ON t.TreatmentID = pt.TreatmentID
ORDER BY p.FullName;

-- 14. Staff headcount per clinic (clinics without assigned staff included)
SELECT c.Name AS Clinic, c.Location, COUNT(sc.StaffID) AS StaffCount
FROM Clinic AS c
LEFT JOIN StaffClinic AS sc ON sc.ClinicID = c.ClinicID
GROUP BY c.ClinicID, c.Name, c.Location
ORDER BY StaffCount DESC, Clinic;

-- 15. Patients with three or more visits (uses the PatientVisits view)
SELECT PatientName, NumberOfVisits, Reason
FROM PatientVisits
WHERE NumberOfVisits >= 3
ORDER BY NumberOfVisits DESC;
