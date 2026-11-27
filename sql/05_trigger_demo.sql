-- =====================================================================
-- File    : 05_trigger_demo.sql   (used in the live demo)
-- Purpose : Prove that trg_block_double_booking rejects clashing slots
-- =====================================================================
USE medicore;

-- Pick an existing appointment to clash with
SELECT appointment_id, doctor_id, appointment_date, duration_minutes, status
FROM appointments
WHERE status <> 'Cancelled'
ORDER BY appointment_id
LIMIT 1;
-- Appointment 1's doctor and time are reused below.

SET @doc  = (SELECT doctor_id        FROM appointments WHERE status <> 'Cancelled' ORDER BY appointment_id LIMIT 1);
SET @time = (SELECT appointment_date FROM appointments WHERE status <> 'Cancelled' ORDER BY appointment_id LIMIT 1);

-- 1) Same doctor, same time          -> REJECTED with an error (ERROR 1644)
INSERT INTO appointments (patient_id, doctor_id, appointment_date, duration_minutes, status)
VALUES (2, @doc, @time, 30, 'Booked');

-- 2) Same doctor, 15 minutes later   -> REJECTED (overlaps the 30-minute slot)
INSERT INTO appointments (patient_id, doctor_id, appointment_date, duration_minutes, status)
VALUES (2, @doc, DATE_ADD(@time, INTERVAL 15 MINUTE), 30, 'Booked');

-- 3) Same doctor, a free slot (Sunday 08:00) -> ACCEPTED
INSERT INTO appointments (patient_id, doctor_id, appointment_date, duration_minutes, status)
VALUES (2, @doc, '2027-01-03 08:00:00', 30, 'Booked');

-- Clean up the demo row
DELETE FROM appointments WHERE appointment_date = '2027-01-03 08:00:00' LIMIT 1;
