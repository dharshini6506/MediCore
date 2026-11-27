-- =====================================================================
-- File    : 02_trigger_and_view.sql   (run SECOND)
-- Purpose : Trigger that blocks double-booking + reporting view
-- =====================================================================
USE medicore;

DROP TRIGGER IF EXISTS trg_block_double_booking;
DROP TRIGGER IF EXISTS trg_block_double_booking_update;
DROP VIEW    IF EXISTS v_appointment_summary;

DELIMITER $$

-- A doctor cannot get two appointments whose time slots overlap.
-- Cancelled appointments free the slot, so they are ignored.
CREATE TRIGGER trg_block_double_booking
BEFORE INSERT ON appointments
FOR EACH ROW
BEGIN
    DECLARE conflicts INT;

    IF NEW.status <> 'Cancelled' THEN
        SELECT COUNT(*) INTO conflicts
        FROM appointments a
        WHERE a.doctor_id = NEW.doctor_id
          AND a.status <> 'Cancelled'
          AND a.appointment_date < DATE_ADD(NEW.appointment_date,
                                            INTERVAL NEW.duration_minutes MINUTE)
          AND DATE_ADD(a.appointment_date,
                       INTERVAL a.duration_minutes MINUTE) > NEW.appointment_date;

        IF conflicts > 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Double booking: doctor already has an appointment in this slot';
        END IF;
    END IF;
END$$

-- Also block overlapping slots when rescheduling or uncancelling an appointment.
CREATE TRIGGER trg_block_double_booking_update
BEFORE UPDATE ON appointments
FOR EACH ROW
BEGIN
    DECLARE conflicts INT;

    IF NEW.status <> 'Cancelled' THEN
        SELECT COUNT(*) INTO conflicts
        FROM appointments a
        WHERE a.doctor_id = NEW.doctor_id
          AND a.appointment_id <> NEW.appointment_id
          AND a.status <> 'Cancelled'
          AND a.appointment_date < DATE_ADD(NEW.appointment_date,
                                            INTERVAL NEW.duration_minutes MINUTE)
          AND DATE_ADD(a.appointment_date,
                       INTERVAL a.duration_minutes MINUTE) > NEW.appointment_date;

        IF conflicts > 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Double booking: doctor already has an appointment in this slot';
        END IF;
    END IF;
END$$

DELIMITER ;

-- Reporting view joining patients, doctors and departments
CREATE VIEW v_appointment_summary AS
SELECT  a.appointment_id,
        a.appointment_date,
        a.status,
        a.waiting_minutes,
        p.patient_id,
        p.patient_name,
        d.doctor_id,
        d.doctor_name,
        dep.department_id,
        dep.department_name
FROM appointments a
JOIN patients    p   ON p.patient_id     = a.patient_id
JOIN doctors     d   ON d.doctor_id      = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id;
