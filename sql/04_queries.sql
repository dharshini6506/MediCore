-- =====================================================================
-- File    : 04_queries.sql   (run FOURTH)
-- Purpose : Business questions answered with SQL
-- =====================================================================
USE medicore;

-- Q1. Appointments by department and hour  -> identify peak hours
--     Features: JOIN, COUNT, GROUP BY
SELECT  dep.department_name,
        HOUR(a.appointment_date) AS hour_of_day,
        COUNT(*)                 AS appointments
FROM appointments a
JOIN doctors     d   ON d.doctor_id = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
GROUP BY dep.department_name, HOUR(a.appointment_date)
ORDER BY dep.department_name, hour_of_day;

-- Q1b. Total appointments per department (busiest departments)
SELECT  dep.department_name, COUNT(*) AS appointments
FROM appointments a
JOIN doctors     d   ON d.doctor_id = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
GROUP BY dep.department_name
ORDER BY appointments DESC;

-- Q1c. Peak hours across the whole hospital
SELECT  HOUR(appointment_date) AS hour_of_day, COUNT(*) AS appointments
FROM appointments
GROUP BY HOUR(appointment_date)
ORDER BY appointments DESC;

-- Q2. Doctor utilisation -> balance workloads
--     Features: JOIN, COUNT, SUM of time-slot minutes, AVG
--     Utilisation % = booked minutes / (working days x 8 hours x 60) x 100
--     (only appointments that actually used the slot: Completed)
SELECT  d.doctor_name,
        dep.department_name,
        COUNT(*)                          AS completed_visits,
        SUM(a.duration_minutes)           AS booked_minutes,
        ROUND(AVG(a.waiting_minutes), 1)  AS avg_wait_minutes,
        ROUND(100.0 * SUM(a.duration_minutes) /
              (COUNT(DISTINCT DATE(a.appointment_date)) * 8 * 60), 1) AS utilisation_pct
FROM appointments a
JOIN doctors     d   ON d.doctor_id = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
WHERE a.status = 'Completed'
GROUP BY d.doctor_id, d.doctor_name, dep.department_name
ORDER BY completed_visits DESC;

-- Q2b. Average waiting time by hour of day
SELECT  HOUR(appointment_date)           AS hour_of_day,
        ROUND(AVG(waiting_minutes), 1)   AS avg_wait_minutes
FROM appointments
WHERE status = 'Completed'
GROUP BY HOUR(appointment_date)
ORDER BY hour_of_day;

-- Q3. No-show rate by department -> improve slot planning
--     Features: CASE, SUM, GROUP BY
--     (Booked/future appointments are excluded - outcome not known yet)
SELECT  dep.department_name,
        COUNT(*)                                          AS total_appointments,
        SUM(CASE WHEN a.status = 'No-show' THEN 1 ELSE 0 END) AS no_shows,
        ROUND(100.0 * SUM(CASE WHEN a.status = 'No-show' THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                          AS no_show_rate_pct
FROM appointments a
JOIN doctors     d   ON d.doctor_id = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
WHERE a.status <> 'Booked'
GROUP BY dep.department_name
ORDER BY no_show_rate_pct DESC;

-- Q4. Top diagnoses -> understand common cases
--     Features: JOIN, COUNT, ORDER BY, LIMIT
SELECT  diagnosis, COUNT(*) AS cases
FROM prescriptions
GROUP BY diagnosis
ORDER BY cases DESC
LIMIT 10;

-- Q5. Appointment status breakdown
SELECT  status, COUNT(*) AS total,
        ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM appointments), 1) AS pct
FROM appointments
GROUP BY status
ORDER BY total DESC;

-- Q6. Revenue and collection by department (bills + payments)
--     Aggregate payments per bill first so multiple partial payments do not double-count billed totals.
SELECT  dep.department_name,
        COUNT(b.bill_id)                      AS bills,
        SUM(b.total_amount)                   AS billed,
        COALESCE(SUM(p.paid_amount), 0)       AS collected
FROM bills b
JOIN appointments a   ON a.appointment_id = b.appointment_id
JOIN doctors d        ON d.doctor_id = a.doctor_id
JOIN departments dep  ON dep.department_id = d.department_id
LEFT JOIN (
    SELECT bill_id, SUM(amount_paid) AS paid_amount
    FROM payments
    GROUP BY bill_id
) p ON p.bill_id = b.bill_id
GROUP BY dep.department_name
ORDER BY billed DESC;

-- Q7. Use the VIEW: 10 latest completed appointments
SELECT * FROM v_appointment_summary
WHERE status = 'Completed'
ORDER BY appointment_date DESC
LIMIT 10;
