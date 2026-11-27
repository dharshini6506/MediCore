"""SQL strings used by the analysis (same logic as sql/04_queries.sql)."""

DEPT_SQL = """
SELECT dep.department_name AS department, COUNT(*) AS appointments
FROM appointments a
JOIN doctors d ON d.doctor_id = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
GROUP BY dep.department_name
ORDER BY appointments DESC
"""

HOUR_SQL = """
SELECT HOUR(appointment_date) AS hour, COUNT(*) AS appointments
FROM appointments
GROUP BY HOUR(appointment_date)
ORDER BY hour
"""

WAIT_SQL = """
SELECT HOUR(appointment_date) AS hour, ROUND(AVG(waiting_minutes), 1) AS avg_wait_minutes
FROM appointments
WHERE status = 'Completed'
GROUP BY HOUR(appointment_date)
ORDER BY hour
"""

UTIL_SQL = """
SELECT d.doctor_name AS doctor,
       COUNT(*) AS completed_visits,
       ROUND(AVG(a.waiting_minutes), 1) AS avg_wait_minutes,
       ROUND(100.0 * SUM(a.duration_minutes) /
             (COUNT(DISTINCT DATE(a.appointment_date)) * 8 * 60), 1) AS utilisation_pct
FROM appointments a
JOIN doctors d ON d.doctor_id = a.doctor_id
WHERE a.status = 'Completed'
GROUP BY d.doctor_id, d.doctor_name
ORDER BY completed_visits DESC
"""

NOSHOW_SQL = """
SELECT dep.department_name AS department,
       COUNT(*) AS total_appointments,
       SUM(CASE WHEN a.status = 'No-show' THEN 1 ELSE 0 END) AS no_shows,
       ROUND(100.0 * SUM(CASE WHEN a.status = 'No-show' THEN 1 ELSE 0 END) / COUNT(*), 1) AS no_show_rate_pct
FROM appointments a
JOIN doctors d ON d.doctor_id = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
WHERE a.status <> 'Booked'
GROUP BY dep.department_name
ORDER BY no_show_rate_pct DESC
"""

DIAG_SQL = """
SELECT diagnosis, COUNT(*) AS cases
FROM prescriptions
GROUP BY diagnosis
ORDER BY cases DESC
LIMIT 10
"""
