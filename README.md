# 🏥 MediCore – Hospital Patient & Appointment Analytics

**Course:** M.Sc. Data Science – DBMS for Analytics (25MSDSR062)
**Student:** S. Dharshini  |  **Reg. No.:** 26MSDSR062
**Databases:** MySQL + MongoDB  |  **Language:** Python (pandas, matplotlib)

Hospitals need to understand patient load, doctor utilisation and waiting times to plan staff and
appointment slots. MediCore stores patients, doctors, departments, appointments, prescriptions and
bills in a **normalised MySQL database (3NF)**, while **lab reports and clinical notes** are stored as
**MongoDB documents** because their fields vary from record to record.

---

## 📁 Project structure

```
MediCore/
├── sql/
│   ├── 01_schema.sql              # database + 7 tables (PK/FK/CHECK) + indexes
│   ├── 02_trigger_and_view.sql    # trg_block_double_booking + v_appointment_summary
│   ├── 03_data.sql                # 7,500+ rows of synthetic sample data
│   ├── 04_queries.sql             # business questions answered with SQL
│   ├── 05_trigger_demo.sql        # live-demo: conflicting insert gets rejected
│   └── run_all.sh                 # loads 01-03 in order
├── mongo/
│   ├── lab_reports.json           # 400 lab-report documents
│   ├── 01_import_and_indexes.js   # indexes (patient_id, department+test_date)
│   ├── 02_crud.js                 # insert / find / update / delete
│   └── 03_aggregation.js          # report count + avg result by department & month
├── python/
│   ├── generate_data.py           # creates 03_data.sql and lab_reports.json
│   ├── db.py                      # MySQL connection (reads .env)
│   ├── queries.py                 # SQL strings used by the analysis
│   ├── analysis.py                # runs queries with pandas, saves charts
│   └── mongo_demo.py              # MongoDB aggregation from Python
├── notebooks/MediCore_analysis.ipynb   # Jupyter version of the analysis
├── outputs/                       # sample charts
├── docs/er_diagram.png / .dot     # ER diagram
├── requirements.txt
├── .env.example
└── README.md
```

## 🗂️ Schema (3NF)

![ER diagram](docs/er_diagram.png)

| Table | Primary key | Foreign keys |
|---|---|---|
| departments | department_id | — |
| doctors | doctor_id | department_id |
| patients | patient_id | — |
| appointments | appointment_id | patient_id, doctor_id |
| prescriptions | prescription_id | appointment_id |
| bills | bill_id | appointment_id |
| payments | payment_id | bill_id |

**Normalisation:** `appointment_id → patient_id, doctor_id, appointment_date, status`.
Department details are stored once; patients and doctors are referenced by ID, so there are no
repeated or partial/transitive dependencies → **3NF**.

**Triggers:** `trg_block_double_booking` (BEFORE INSERT) and `trg_block_double_booking_update` (BEFORE UPDATE)
on `appointments` reject an appointment if the same doctor already has an overlapping, non-cancelled slot.
**View:** `v_appointment_summary` joins patients, doctors and departments for reporting.

## ⚙️ How to run

**Requirements:** MySQL 8.0.16+ (needed for `CHECK` constraints), MongoDB 6+ with `mongosh` and
`mongoimport`, Python 3.9+.

### 1. MySQL
```bash
mysql -u root -p < sql/01_schema.sql
mysql -u root -p < sql/02_trigger_and_view.sql
mysql -u root -p < sql/03_data.sql
mysql -u root -p < sql/04_queries.sql        # run the business queries
mysql -u root -p < sql/05_trigger_demo.sql   # trigger demo (statements 1 and 2 fail on purpose)
```
(or `./sql/run_all.sh root` for the first three). In MySQL Workbench, open and run each file in order.
For the trigger demo, run the statements one at a time (the first two show the error).

### 2. Python analysis
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # then put your MySQL password in .env
python python/analysis.py                             # prints tables + saves charts to outputs/
jupyter notebook notebooks/MediCore_analysis.ipynb    # or use the notebook
```

### 3. MongoDB
```bash
mongoimport --db medicore --collection lab_reports --jsonArray --drop --file mongo/lab_reports.json
mongosh medicore mongo/01_import_and_indexes.js
mongosh medicore mongo/02_crud.js
mongosh medicore mongo/03_aggregation.js
python python/mongo_demo.py                           # optional: run the aggregation from Python
```

### Re-generating the data (optional)
`python python/generate_data.py` rebuilds `sql/03_data.sql` and `mongo/lab_reports.json`
(fixed random seed, so the output is reproducible).

## 📊 Business questions

| Question | SQL features | Business use |
|---|---|---|
| Appointments by department and hour | JOIN, COUNT, GROUP BY | Identify peak hours |
| Doctor utilisation & waiting time | JOIN, COUNT, SUM, AVG | Balance workloads |
| No-show rate by department | CASE, SUM, GROUP BY | Improve slot planning |
| Top diagnoses | COUNT, ORDER BY, LIMIT | Understand common cases |
| Billing & collections | JOIN, LEFT JOIN, SUM | Track revenue |

## 🍃 SQL vs MongoDB

| Aspect | MySQL | MongoDB |
|---|---|---|
| Schema | Structured tables | Flexible documents |
| Relations | Foreign keys, JOINs | Embedded fields, `$lookup` |
| Used here for | Patients, visits, bills (transactions, reporting) | Lab reports, clinical notes (variable fields) |

Some lab-report documents carry extra fields (`fasting`, `reviewed_by`) – this works without any schema change.

## 📈 Sample outputs (from the generated dataset)

| | |
|---|---|
| ![Dept](outputs/appointments_by_department.png) | ![Hour](outputs/appointments_by_hour.png) |
| ![Wait](outputs/waiting_time_by_hour.png) | ![NoShow](outputs/noshow_by_department.png) |

Findings in the sample data: appointments peak at **10:00–11:00**; **Dermatology** and **General Medicine**
have the highest no-show rates; waiting time grows through the morning. *Numbers will differ if you
regenerate or replace the data.*

## 📝 Data source
All data is **synthetic**, created by `python/generate_data.py` (no real patients). Names, dates,
diagnoses and amounts are random with a fixed seed.

## 🎤 Live demo plan
1. Show the schema and ER diagram in MySQL
2. Run `05_trigger_demo.sql` – the conflicting insert is rejected
3. Run department, utilisation and no-show queries (`04_queries.sql`)
4. Run the Python notebook and show the charts
5. Run the MongoDB CRUD and aggregation scripts
