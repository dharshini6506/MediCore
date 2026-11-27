"""
generate_data.py
Creates the SYNTHETIC sample dataset used by MediCore.

Outputs
  sql/03_data.sql          -> INSERT statements for MySQL (500+ rows)
  mongo/lab_reports.json   -> lab report documents for MongoDB

All names/values are randomly generated (seed fixed, so results are
reproducible). No real patient data is used.

Run:  python python/generate_data.py
"""
import json
import random
from datetime import datetime, timedelta, date
from pathlib import Path

random.seed(42)
ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- lookups
DEPARTMENTS = [  # name, floor, consultation fee
    ("Cardiology", 3, 800), ("Orthopedics", 2, 600), ("Pediatrics", 1, 400),
    ("Dermatology", 2, 500), ("General Medicine", 1, 300), ("Neurology", 4, 900),
]
DOCTOR_NAMES = [
    "Arun Kumar", "Meena Iyer", "Rajesh Nair", "Priya Menon", "Suresh Babu",
    "Kavitha Rao", "Vikram Singh", "Anitha Reddy", "Karthik Subramanian",
    "Lakshmi Narayan", "Farhan Sheikh", "Deepa Joseph", "Naveen Chandran",
    "Revathi Pillai", "Sanjay Gupta", "Divya Krishnan", "Mohan Das", "Shalini Verma",
]
FIRST = ["Aarav", "Ananya", "Vihaan", "Diya", "Arjun", "Ishita", "Rohan", "Kavya",
         "Sai", "Nisha", "Karan", "Pooja", "Aditya", "Sneha", "Harini", "Gokul",
         "Meera", "Dev", "Janani", "Ravi", "Swetha", "Vignesh", "Nandini", "Bala",
         "Tharun", "Abinaya", "Hari", "Keerthi", "Madhan", "Sowmya"]
LAST = ["Kumar", "Sharma", "Iyer", "Nair", "Reddy", "Pillai", "Das", "Raj",
        "Menon", "Gupta", "Krishnan", "Rao", "Singh", "Joseph", "Patel", "Murugan"]
CITIES = ["Coimbatore", "Chennai", "Madurai", "Salem", "Tiruppur", "Erode", "Trichy"]

DIAGNOSES = {  # department -> [(diagnosis, medicine, dosage)]
    "Cardiology": [("Hypertension", "Amlodipine", "5mg once daily"),
                   ("Angina", "Isosorbide", "10mg twice daily"),
                   ("Arrhythmia", "Metoprolol", "25mg twice daily")],
    "Orthopedics": [("Knee Osteoarthritis", "Diclofenac", "50mg twice daily"),
                    ("Lower Back Pain", "Ibuprofen", "400mg thrice daily"),
                    ("Fracture Follow-up", "Calcium + Vit D", "1 tablet daily")],
    "Pediatrics": [("Viral Fever", "Paracetamol", "250mg thrice daily"),
                   ("Common Cold", "Cetirizine", "5mg once daily"),
                   ("Gastroenteritis", "ORS + Zinc", "20mg once daily")],
    "Dermatology": [("Eczema", "Hydrocortisone cream", "Apply twice daily"),
                    ("Acne", "Clindamycin gel", "Apply at night"),
                    ("Fungal Infection", "Clotrimazole", "Apply twice daily")],
    "General Medicine": [("Type 2 Diabetes", "Metformin", "500mg twice daily"),
                         ("Viral Fever", "Paracetamol", "500mg thrice daily"),
                         ("Hypertension", "Telmisartan", "40mg once daily"),
                         ("Gastritis", "Pantoprazole", "40mg before breakfast")],
    "Neurology": [("Migraine", "Sumatriptan", "50mg as needed"),
                  ("Epilepsy Follow-up", "Levetiracetam", "500mg twice daily"),
                  ("Neuropathy", "Pregabalin", "75mg at night")],
}
PAY_METHODS = ["Cash", "Card", "UPI", "Insurance"]
LAB_TESTS = [  # name, unit, low, high
    ("Blood Glucose", "mg/dL", 70, 180), ("Hemoglobin", "g/dL", 8, 16),
    ("Cholesterol", "mg/dL", 130, 260), ("Creatinine", "mg/dL", 0.5, 2.0),
    ("Blood Pressure (Systolic)", "mmHg", 100, 170), ("Vitamin D", "ng/mL", 10, 60),
]
NOTES = ["Routine follow-up", "Patient reports mild symptoms", "Repeat test advised",
         "Values within expected range", "Needs dietary changes", "Referred for review",
         "No complaints this visit", "Medication adjusted"]
TAGS = ["lab", "follow-up", "routine", "urgent", "fasting", "repeat"]

q = lambda s: "'" + str(s).replace("'", "''") + "'"   # SQL string quoting

# ---------------------------------------------------------------- build data
departments = [(i + 1, n, fl, fee) for i, (n, fl, fee) in enumerate(DEPARTMENTS)]
dept_name = {d[0]: d[1] for d in departments}
dept_fee = {d[0]: d[3] for d in departments}

doctors = []
for i, name in enumerate(DOCTOR_NAMES):
    dep = departments[i % len(departments)]       # 3 doctors per department
    doctors.append((i + 1, "Dr. " + name, dep[1], "9" + str(random.randint(100000000, 999999999)), dep[0]))

patients = []
for i in range(300):
    dob = date(1940, 1, 1) + timedelta(days=random.randint(0, 365 * 84))
    patients.append((i + 1, f"{random.choice(FIRST)} {random.choice(LAST)}",
                     random.choice(["Male", "Female", "Female", "Male", "Other"] if random.random() < .02
                                   else ["Male", "Female"]),
                     dob, "8" + str(random.randint(100000000, 999999999)), random.choice(CITIES)))

# Appointments: weekdays in Oct 2026 (past) + a few booked in Dec 2026 (future).
# Time slots are 30 min between 09:00 and 16:30 -> peak hours weighted 10-12.
slots = [(h, m) for h in range(9, 17) for m in (0, 30)]
slot_weights = [3 if 10 <= h < 12 else (2 if h in (9, 14, 15) else 1) for h, m in slots]

def weekdays(start, end):
    d = start
    while d <= end:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)

past_days = list(weekdays(date(2026, 10, 1), date(2026, 10, 30)))
future_days = list(weekdays(date(2026, 12, 1), date(2026, 12, 18)))

used = set()           # (doctor_id, datetime) -> guarantees NO overlaps (30-min slots)
appointments = []
hour_wait_base = {h: (5 + (h - 9) * 4 if h < 13 else 10 + (h - 13) * 3) for h in range(9, 17)}
dep_noshow = {"Cardiology": .07, "Orthopedics": .10, "Pediatrics": .08,
              "Dermatology": .16, "General Medicine": .12, "Neurology": .09}

while len(appointments) < 2400:
    doc = random.choice(doctors)
    is_future = random.random() < 0.06
    day = random.choice(future_days if is_future else past_days)
    h, m = random.choices(slots, weights=slot_weights)[0]
    when = datetime(day.year, day.month, day.day, h, m)
    if (doc[0], when) in used:
        continue
    used.add((doc[0], when))
    if is_future:
        status, wait = "Booked", 0
    else:
        r = random.random()
        dn = dept_name[doc[4]]
        if r < dep_noshow[dn]:
            status, wait = "No-show", 0
        elif r < dep_noshow[dn] + 0.08:
            status, wait = "Cancelled", 0
        else:
            status = "Completed"
            wait = max(0, int(random.gauss(hour_wait_base[h], 6)))
    appointments.append([0, random.choice(patients)[0], doc[0], when, 30, status, wait])

appointments.sort(key=lambda a: a[3])           # chronological order of insertion
for i, a in enumerate(appointments):
    a[0] = i + 1

doc_dept = {d[0]: d[4] for d in doctors}
prescriptions, bills, payments = [], [], []
for a in appointments:
    if a[5] != "Completed":
        continue
    dn = dept_name[doc_dept[a[2]]]
    if random.random() < 0.8:                    # 80% of visits get a prescription
        dx, med, dose = random.choice(DIAGNOSES[dn])
        prescriptions.append((len(prescriptions) + 1, a[0], dx, med, dose, random.choice([3, 5, 7, 10, 14, 30])))
    fee = dept_fee[doc_dept[a[2]]]
    total = fee + random.choice([0, 0, 150, 300, 500, 1200])   # fee + tests/procedures
    st = random.choices(["Paid", "Partial", "Pending"], weights=[75, 10, 15])[0]
    bills.append((len(bills) + 1, a[0], total, st))
    pay_day = a[3].date() + timedelta(days=random.randint(0, 3))
    if st == "Paid":
        payments.append((len(payments) + 1, len(bills), total, random.choice(PAY_METHODS), pay_day))
    elif st == "Partial":
        payments.append((len(payments) + 1, len(bills), round(total * 0.5, 2), random.choice(PAY_METHODS), pay_day))

# ---------------------------------------------------------------- write SQL
def block(table, cols, rows, fmt, chunk=100):
    out = []
    for i in range(0, len(rows), chunk):
        vals = ",\n  ".join("(" + ", ".join(fmt(r)) + ")" for r in rows[i:i + chunk])
        out.append(f"INSERT INTO {table} ({cols}) VALUES\n  {vals};\n")
    return "\n".join(out)

sql = ["-- =====================================================================",
       "-- File    : 03_data.sql   (run THIRD)  -- AUTO-GENERATED by python/generate_data.py",
       "-- Purpose : Synthetic sample data (no real patients)",
       "-- =====================================================================",
       "USE medicore;", ""]
sql.append(block("departments", "department_id, department_name, floor_no, consultation_fee", departments,
                 lambda r: [str(r[0]), q(r[1]), str(r[2]), str(r[3])]))
sql.append(block("doctors", "doctor_id, doctor_name, specialization, phone, department_id", doctors,
                 lambda r: [str(r[0]), q(r[1]), q(r[2]), q(r[3]), str(r[4])]))
sql.append(block("patients", "patient_id, patient_name, gender, date_of_birth, phone, city", patients,
                 lambda r: [str(r[0]), q(r[1]), q(r[2]), q(r[3]), q(r[4]), q(r[5])]))
sql.append("-- The trigger trg_block_double_booking checks every row below")
sql.append(block("appointments",
                 "appointment_id, patient_id, doctor_id, appointment_date, duration_minutes, status, waiting_minutes",
                 appointments,
                 lambda r: [str(r[0]), str(r[1]), str(r[2]), q(r[3].strftime("%Y-%m-%d %H:%M:%S")),
                            str(r[4]), q(r[5]), str(r[6])]))
sql.append(block("prescriptions", "prescription_id, appointment_id, diagnosis, medicine, dosage, duration_days",
                 prescriptions, lambda r: [str(r[0]), str(r[1]), q(r[2]), q(r[3]), q(r[4]), str(r[5])]))
sql.append(block("bills", "bill_id, appointment_id, total_amount, bill_status", bills,
                 lambda r: [str(r[0]), str(r[1]), str(r[2]), q(r[3])]))
sql.append(block("payments", "payment_id, bill_id, amount_paid, payment_method, payment_date", payments,
                 lambda r: [str(r[0]), str(r[1]), str(r[2]), q(r[3]), q(r[4])]))
(ROOT / "sql" / "03_data.sql").write_text("\n".join(sql))

# ---------------------------------------------------------------- MongoDB docs
completed_patients = [(a[1], dept_name[doc_dept[a[2]]]) for a in appointments if a[5] == "Completed"]
lab_days = [date(2026, 7, 1) + timedelta(days=i) for i in range(122)]      # Jul 1 - Oct 30
labs = []
for pid, dn in random.sample(completed_patients, 400):
    when = datetime.combine(random.choice(lab_days), datetime.min.time())
    name, unit, lo, hi = random.choice(LAB_TESTS)
    val = round(random.uniform(lo, hi), 1)
    doc = {
        "patient_id": pid, "department": dn, "test_name": name,
        "test_date": {"$date": when.strftime("%Y-%m-%dT00:00:00Z")},
        "result": str(val), "numeric_result": val, "unit": unit,
        "clinical_note": random.choice(NOTES),
        "tags": ["lab"] + random.sample(TAGS[1:], random.randint(1, 2)),
    }
    if random.random() < 0.25:                    # flexible schema: some docs have extra fields
        doc["fasting"] = random.choice([True, False])
    if random.random() < 0.15:
        doc["reviewed_by"] = random.choice(DOCTOR_NAMES)
    labs.append(doc)
(ROOT / "mongo" / "lab_reports.json").write_text(json.dumps(labs, indent=1))

total_rows = sum(map(len, [departments, doctors, patients, appointments, prescriptions, bills, payments]))
print(f"departments={len(departments)} doctors={len(doctors)} patients={len(patients)} "
      f"appointments={len(appointments)} prescriptions={len(prescriptions)} "
      f"bills={len(bills)} payments={len(payments)}  -> {total_rows} SQL rows")
print(f"lab_reports documents={len(labs)}")
