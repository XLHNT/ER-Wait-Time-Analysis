"""Recompute every number in README.md from the ER wait-time CSV.

Data: the public "ER Wait Time" practice dataset (5,000 visits, 5 hospitals, 19 columns).
Run:  pip install duckdb
      python analysis/verify_findings.py path/to/er_wait_times.csv
Same logic as the T-SQL in sql/, ported to DuckDB.
"""
import sys
import duckdb

csv = sys.argv[1] if len(sys.argv) > 1 else "data/er_wait_times.csv"
db = duckdb.connect()
db.sql(f"CREATE TABLE er AS SELECT * FROM read_csv_auto('{csv}', header=true)")


def show(title, sql):
    print(f"\n## {title}")
    rel = db.sql(sql)
    print(" | ".join(rel.columns))
    for row in rel.fetchall():
        print(" | ".join(str(v) for v in row))


show("Overview", """
SELECT COUNT(*) AS visits, COUNT(DISTINCT "Hospital ID") AS hospitals,
       ROUND(AVG("Total Wait Time (min)"),1) AS avg_wait_min,
       MEDIAN("Total Wait Time (min)") AS median_wait_min,
       ROUND(100*AVG(("Patient Outcome" = 'Left Without Being Seen')::INT),1) AS left_without_being_seen_pct
FROM er""")

show("Wait by urgency (time to medical professional vs target)", """
SELECT "Urgency Level" AS urgency, COUNT(*) AS visits,
       ROUND(AVG("Time to Medical Professional (min)"),1) AS avg_min_to_clinician,
       ROUND(AVG("Total Wait Time (min)"),1) AS avg_total_wait,
       ROUND(100*AVG(("Time to Medical Professional (min)" > CASE "Urgency Level"
             WHEN 'Critical' THEN 10 WHEN 'High' THEN 30 WHEN 'Medium' THEN 60 ELSE 120 END)::INT),1) AS pct_over_target,
       ROUND(100*AVG(("Patient Outcome" = 'Left Without Being Seen')::INT),1) AS lwbs_pct
FROM er GROUP BY 1 ORDER BY 3""")

show("Day of week", """
SELECT "Day of Week" AS day, COUNT(*) AS visits, ROUND(AVG("Total Wait Time (min)"),1) AS avg_wait_min
FROM er GROUP BY 1 ORDER BY 3 DESC""")

show("Nurse-to-patient ratio vs satisfaction (1-5 scale)", """
SELECT "Nurse-to-Patient Ratio" AS patients_per_nurse, COUNT(*) AS visits,
       ROUND(AVG("Total Wait Time (min)"),1) AS avg_wait_min,
       ROUND(AVG("Patient Satisfaction"),2) AS avg_satisfaction
FROM er GROUP BY 1 ORDER BY 1""")

show("What moves satisfaction and wait (correlation)", """
SELECT ROUND(CORR("Total Wait Time (min)", "Patient Satisfaction"),2) AS wait_vs_satisfaction,
       ROUND(CORR("Nurse-to-Patient Ratio", "Total Wait Time (min)"),2) AS nurse_load_vs_wait,
       ROUND(CORR("Specialist Availability", "Total Wait Time (min)"),2) AS specialists_vs_wait,
       ROUND(CORR("Facility Size (Beds)", "Total Wait Time (min)"),2) AS beds_vs_wait
FROM er""")

show("Hospitals", """
SELECT "Hospital Name" AS hospital, COUNT(*) AS visits, ROUND(AVG("Total Wait Time (min)"),1) AS avg_wait_min,
       ROUND(AVG("Patient Satisfaction"),2) AS avg_satisfaction
FROM er GROUP BY 1 ORDER BY 3""")

assert db.sql("SELECT COUNT(*) FROM er").fetchall()[0][0] > 0
print("\nself-check passed")
