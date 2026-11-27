"""
analysis.py - connects to MySQL, runs the business queries with pandas
and saves charts into the outputs/ folder.

Run (after the SQL files have been loaded):
    python python/analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                     # save charts without opening a window
import matplotlib.pyplot as plt
import pandas as pd

from db import get_connection
import queries as Q

OUT = Path(__file__).resolve().parent.parent / "outputs"
OUT.mkdir(exist_ok=True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)
    print("saved", OUT / name)


def main():
    conn = get_connection()
    dept = pd.read_sql(Q.DEPT_SQL, conn)
    hours = pd.read_sql(Q.HOUR_SQL, conn)
    wait = pd.read_sql(Q.WAIT_SQL, conn)
    util = pd.read_sql(Q.UTIL_SQL, conn)
    noshow = pd.read_sql(Q.NOSHOW_SQL, conn)
    diag = pd.read_sql(Q.DIAG_SQL, conn)
    conn.close()

    for title, df in [("Appointments by department", dept), ("Doctor utilisation", util),
                      ("No-show rate", noshow), ("Top diagnoses", diag)]:
        print(f"\n== {title} ==")
        print(df.to_string(index=False))

    ax = dept.plot.bar(x="department", y="appointments", legend=False, color="#2a7fba", figsize=(8, 4.5))
    ax.set(title="Appointments by department", xlabel="", ylabel="Appointments")
    plt.xticks(rotation=30, ha="right")
    save(ax.figure, "appointments_by_department.png")

    ax = hours.plot.bar(x="hour", y="appointments", legend=False, color="#2a7fba", figsize=(8, 4.5))
    ax.set(title="Appointments by hour of day (peak hours)", xlabel="Hour", ylabel="Appointments")
    save(ax.figure, "appointments_by_hour.png")

    ax = wait.plot(x="hour", y="avg_wait_minutes", marker="o", legend=False, color="#d9622b", figsize=(8, 4.5))
    ax.set(title="Average waiting time by hour", xlabel="Hour", ylabel="Minutes")
    save(ax.figure, "waiting_time_by_hour.png")

    ax = noshow.plot.bar(x="department", y="no_show_rate_pct", legend=False, color="#b5453a", figsize=(8, 4.5))
    ax.set(title="No-show rate by department", xlabel="", ylabel="% of appointments")
    plt.xticks(rotation=30, ha="right")
    save(ax.figure, "noshow_by_department.png")

    top = util.sort_values("utilisation_pct")
    ax = top.plot.barh(x="doctor", y="utilisation_pct", legend=False, color="#3f9b6b", figsize=(8, 6))
    ax.set(title="Doctor utilisation (%)", xlabel="Utilisation %", ylabel="")
    save(ax.figure, "doctor_utilisation.png")

    ax = diag.sort_values("cases").plot.barh(x="diagnosis", y="cases", legend=False, color="#7a5ea8", figsize=(8, 5))
    ax.set(title="Top diagnoses", xlabel="Cases", ylabel="")
    save(ax.figure, "top_diagnoses.png")


if __name__ == "__main__":
    main()
