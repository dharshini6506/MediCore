-- =====================================================================
-- MediCore : Hospital Patient and Appointment Analytics
-- File    : 01_schema.sql   (run this FIRST)
-- Purpose : Creates the database, 7 normalised tables (3NF) and indexes
-- =====================================================================

DROP DATABASE IF EXISTS medicore;
CREATE DATABASE medicore CHARACTER SET utf8mb4;
USE medicore;

-- 1. Departments : department details are stored ONCE (removes redundancy)
CREATE TABLE departments (
    department_id   INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(60) NOT NULL UNIQUE,
    floor_no        INT NOT NULL,
    consultation_fee DECIMAL(8,2) NOT NULL CHECK (consultation_fee > 0)
);

-- 2. Doctors : refer to a department by ID
CREATE TABLE doctors (
    doctor_id      INT AUTO_INCREMENT PRIMARY KEY,
    doctor_name    VARCHAR(80) NOT NULL,
    specialization VARCHAR(80) NOT NULL,
    phone          VARCHAR(15),
    department_id  INT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

-- 3. Patients
CREATE TABLE patients (
    patient_id    INT AUTO_INCREMENT PRIMARY KEY,
    patient_name  VARCHAR(80) NOT NULL,
    gender        ENUM('Male','Female','Other') NOT NULL,
    date_of_birth DATE NOT NULL,
    phone         VARCHAR(15),
    city          VARCHAR(50)
);

-- 4. Appointments : links a patient with a doctor at a date/time
--    Functional dependency:
--    appointment_id -> patient_id, doctor_id, appointment_date, status
CREATE TABLE appointments (
    appointment_id   INT AUTO_INCREMENT PRIMARY KEY,
    patient_id       INT NOT NULL,
    doctor_id        INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    duration_minutes INT NOT NULL DEFAULT 30,
    status           ENUM('Booked','Completed','Cancelled','No-show') NOT NULL,
    waiting_minutes  INT DEFAULT 0,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id)  REFERENCES doctors(doctor_id),
    CHECK (waiting_minutes >= 0),
    CHECK (duration_minutes > 0)
);

-- 5. Prescriptions : diagnosis + medicine given in an appointment
CREATE TABLE prescriptions (
    prescription_id INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id  INT NOT NULL,
    diagnosis       VARCHAR(100) NOT NULL,
    medicine        VARCHAR(100) NOT NULL,
    dosage          VARCHAR(50),
    duration_days   INT,
    FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
);

-- 6. Bills : one bill per completed appointment
CREATE TABLE bills (
    bill_id        INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT NOT NULL UNIQUE,
    total_amount   DECIMAL(10,2) NOT NULL CHECK (total_amount >= 0),
    bill_status    ENUM('Paid','Partial','Pending') NOT NULL,
    FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
);

-- 7. Payments : one bill can receive several payments
CREATE TABLE payments (
    payment_id     INT AUTO_INCREMENT PRIMARY KEY,
    bill_id        INT NOT NULL,
    amount_paid    DECIMAL(10,2) NOT NULL CHECK (amount_paid > 0),
    payment_method ENUM('Cash','Card','UPI','Insurance') NOT NULL,
    payment_date   DATE NOT NULL,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id)
);

-- Indexes to speed up the reporting queries
CREATE INDEX idx_appt_date   ON appointments(appointment_date);
CREATE INDEX idx_appt_doctor ON appointments(doctor_id, appointment_date);
CREATE INDEX idx_appt_status ON appointments(status);
