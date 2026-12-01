CREATE DATABASE DentalClinic0;
USE DentalClinic0;
CREATE TABLE Staff (
    StaffID INT PRIMARY KEY NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Position VARCHAR(100) NOT NULL,
    Gender ENUM('Female','Male') DEFAULT 'Female'
);
CREATE TABLE Receptionist (
    RecepID INT PRIMARY KEY NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Phone VARCHAR(20) NOT NULL,
    StaffID INT,
    FOREIGN KEY (StaffID) REFERENCES Staff(StaffID) ON DELETE SET NULL
);
CREATE TABLE Clinic (
    ClinicID INT PRIMARY KEY NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Location VARCHAR(100) NOT NULL
); 
CREATE TABLE StaffClinic (
    StaffID INT NOT NULL,
    ClinicID INT NOT NULL,
    PRIMARY KEY (StaffID, ClinicID),
    FOREIGN KEY (StaffID) REFERENCES Staff(StaffID) ON DELETE CASCADE,
    FOREIGN KEY (ClinicID) REFERENCES Clinic(ClinicID) ON DELETE CASCADE
);
CREATE TABLE Patient (
    PID INT PRIMARY KEY NOT NULL,
    FullName VARCHAR(100) NOT NULL,
    Phone VARCHAR(20) NOT NULL,
    Address VARCHAR(200) NOT NULL
);
CREATE TABLE Dentist (
    DID INT PRIMARY KEY NOT NULL,
    FullName VARCHAR(100) NOT NULL,
    Specialty VARCHAR(100) NOT NULL,
    Raank VARCHAR(50) NOT NULL
);
CREATE TABLE PatientDentist (
    PID INT NOT NULL,
    DID INT NOT NULL,
    PRIMARY KEY (PID, DID),
    FOREIGN KEY (PID) REFERENCES Patient(PID) ON DELETE CASCADE,
    FOREIGN KEY (DID) REFERENCES Dentist(DID) ON DELETE CASCADE
);
CREATE TABLE Treatment (
    TreatmentID INT PRIMARY KEY NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Duration INT NOT NULL
);
CREATE TABLE PatientTreatment (
    PID INT NOT NULL,
    TreatmentID INT NOT NULL,
    PRIMARY KEY (PID, TreatmentID),
    FOREIGN KEY (PID) REFERENCES Patient(PID) ON DELETE CASCADE,
    FOREIGN KEY (TreatmentID) REFERENCES Treatment(TreatmentID) ON DELETE CASCADE
);

CREATE TABLE Medicine (
    MedicineID INT PRIMARY KEY NOT NULL,
    Code VARCHAR(20) NOT NULL,
    Price DECIMAL(10,2) NOT NULL,
    Quantity INT NOT NULL,
    PID INT,
    FOREIGN KEY (PID) REFERENCES Patient(PID) ON DELETE SET NULL
);
CREATE TABLE MedicalRecord (
    RecordID INT PRIMARY KEY NOT NULL,
    Reason TEXT NOT NULL,
    NumOfVisit INT NOT NULL,
    PID INT,
    FOREIGN KEY (PID) REFERENCES Patient(PID) ON DELETE SET NULL
);
CREATE TABLE ReceptionistPatient (
    RecepID INT NOT NULL,
    PID INT NOT NULL,
    PRIMARY KEY (RecepID, PID),
    FOREIGN KEY (RecepID) REFERENCES Receptionist(RecepID) ON DELETE CASCADE,
    FOREIGN KEY (PID) REFERENCES Patient(PID) ON DELETE CASCADE
);
CREATE TABLE Appointment (
    AppointmentID INT PRIMARY KEY NOT NULL,
    DID INT NOT NULL,
    PID INT NOT NULL,
    RecepID INT NOT NULL,
    Time TIME NOT NULL,
    Date DATE NOT NULL,
    States VARCHAR(50) NOT NULL,
    FOREIGN KEY (DID) REFERENCES Dentist(DID) ON DELETE RESTRICT,
    FOREIGN KEY (PID) REFERENCES Patient(PID) ON DELETE RESTRICT,
    FOREIGN KEY (RecepID) REFERENCES Receptionist(RecepID) ON DELETE RESTRICT
);
INSERT INTO Staff VALUES
(1,'Nasser Ali','Manager','Male'),
(2,'Layla Ahmed','Nurse','Female'),
(3,'Raghad Saleh','Receptionist','Female'),
(4,'Mona Hassan','Cleaner','Female'),
(5,'Ahmed Saeed','Assistant','Male'),
(6,'Sara Khalid','Nurse','Female');
INSERT INTO Receptionist VALUES
(100,'Raghad Saleh','0551111222',3),
(101,'Reem Khaled','0509998877',3),
(102,'Noura Ali','0593332211',3),
(103,'Manar Hassan','0587776655',3),
(104,'Hala Omar','0555647382',3),
(105,'Arwa Mohamed','0539382711',3);
INSERT INTO Clinic VALUES
(1,'Dental Care','Riyadh'),
(2,'Smile Clinic','Jeddah'),
(3,'Pearl Dental','Dammam'),
(4,'Perfect Smile','Riyadh'),
(5,'Happy Teeth','Mecca'),
(6,'White Clinic','Taif');
INSERT INTO StaffClinic VALUES
(2,1),(3,1),(5,2),(6,3),(4,4),(1,5);
INSERT INTO Patient VALUES
(10,'Huda Salem','0555543211','Riyadh'),
(11,'Sara Ali','0587654321','Jeddah'),
(12,'Maha Saad','0501239876','Dammam'),
(13,'Lama Faisal','0559873214','Riyadh'),
(14,'Khaled Naser','0593214786','Mecca'),
(15,'Aisha Sulaiman','0509991122','Taif');
INSERT INTO Dentist VALUES
(200,'Dr. Nabil Ahmed','Orthodontist','Senior'),
(201,'Dr. Layan Saeed','Pediatric Dentist','Junior'),
(202,'Dr. Rawan Sulaiman','Endodontist','Senior'),
(203,'Dr. Faisal Omar','Cosmetic Dentist','Consultant'),
(204,'Dr. Mona Ali','Oral Surgeon','Senior'),
(205,'Dr. Samer Abdul','General Dentist','Junior');

INSERT INTO PatientDentist VALUES
(10,200),(11,203),(12,202),(13,205),(14,201),(15,204);

INSERT INTO Treatment VALUES
(1,'Teeth Scaling',30),
(2,'Filling',45),
(3,'Root Canal',90),
(4,'Braces Checkup',20),
(5,'Whitening',60),
(6,'Extraction',40);

INSERT INTO PatientTreatment VALUES
(10,1),(11,5),(12,3),(13,2),(14,6),(15,4);

INSERT INTO Medicine VALUES
(1,'A100',50.00,2,10),
(2,'B220',120.00,1,11),
(3,'C333',80.00,3,12),
(4,'D444',20.00,1,13),
(5,'E555',60.00,1,14),
(6,'F666',40.00,2,15);

INSERT INTO MedicalRecord VALUES
(1,'Tooth Pain',3,10),
(2,'Gum Bleeding',2,11),
(3,'Cavity Treatment',4,12),
(4,'Whitening Follow-up',1,13),
(5,'Extraction Recovery',2,14),
(6,'Braces Adjustment',3,15);

INSERT INTO ReceptionistPatient VALUES
(100,10),(101,11),(102,12),(103,13),(104,14),(105,15);

INSERT INTO Appointment VALUES
(500,200,10,100,'10:00:00','2024-11-01','Done'),
(501,201,11,101,'12:00:00','2024-11-02','Pending'),
(502,202,12,102,'11:00:00','2024-11-03','Cancelled'),
(503,203,13,103,'09:30:00','2024-11-04','Done'),
(504,204,14,104,'15:00:00','2024-11-05','Pending'),
(505,205,15,105,'16:00:00','2024-11-06','Done');

SELECT * FROM Dentist WHERE Specialty = 'Orthodontist';
SELECT FullName, Specialty FROM Dentist ORDER BY Raank DESC;
SELECT COUNT(*) AS TotalDentists FROM Dentist;
SELECT DISTINCT Specialty FROM Dentist;
SELECT AVG(DID) AS AvgID FROM Dentist;

SELECT * FROM Patient ORDER BY FullName ASC;
SELECT COUNT(*) AS TotalPatients FROM Patient;
SELECT FullName, Phone FROM Patient WHERE PID < 14;
SELECT PID, FullName FROM Patient;

SELECT * FROM Appointment ORDER BY Date ASC;
SELECT COUNT(*) AS TotalAppointments FROM Appointment;
SELECT MAX(Date) AS Latest FROM Appointment;

SELECT * FROM Medicine WHERE Price > 50;
SELECT SUM(Price) AS TotalMedicineCost FROM Medicine;

SELECT * FROM Treatment WHERE Duration > 30;
SELECT COUNT(*) AS TotalTreatments FROM Treatment;

SELECT Appointment.AppointmentID, Patient.FullName, Dentist.FullName AS DentistName
FROM Appointment
JOIN Patient ON Appointment.PID = Patient.PID
JOIN Dentist ON Appointment.DID = Dentist.DID;

DROP VIEW IF EXISTS PatientVisits;

CREATE VIEW PatientVisits AS
SELECT Patient.FullName, MedicalRecord.NumOfVisit, MedicalRecord.Reason
FROM Patient
JOIN MedicalRecord ON Patient.PID = MedicalRecord.PID;
DROP VIEW IF EXISTS DentistPatients;

CREATE VIEW DentistPatients AS
SELECT Dentist.FullName AS Dentist, Patient.FullName AS Patient
FROM Dentist
JOIN PatientDentist ON Dentist.DID = PatientDentist.DID
JOIN Patient ON Patient.PID = PatientDentist.PID;

DROP TABLE IF EXISTS ReceptionistClinic;

CREATE TABLE ReceptionistClinic (
  RecepID INT,
  ClinicID INT,
  PRIMARY KEY (RecepID, ClinicID),
  FOREIGN KEY (RecepID) REFERENCES Receptionist(RecepID),
  FOREIGN KEY (ClinicID) REFERENCES Clinic(ClinicID)
);