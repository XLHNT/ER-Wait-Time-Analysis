# Emergency Room Wait Time & Operations Analysis

![SQL](https://img.shields.io/badge/SQL-T--SQL%20%7C%20DuckDB-CC2927?style=flat-square&logo=microsoft-sql-server)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)
![Analysis](https://img.shields.io/badge/Analysis-Healthcare%20Operations-4CAF50?style=flat-square)

What makes ER patients wait, how does waiting affect satisfaction, and what should a manager change first?

**Data:** public "ER Wait Time" practice dataset. **5,000 visits** across **5 hospitals**, 19 columns: urgency, nurse-to-patient ratio, specialist availability, beds, registration/triage/clinician times, outcome, and satisfaction (1–5). The data is synthetic, so the findings show the method, not real hospitals.

**Tools:** SQL Server (T-SQL) in [`sql/`](sql/); DuckDB + Python in [`analysis/verify_findings.py`](analysis/verify_findings.py) reproduces every number below ([output](insights/verified_output.txt)).

![Power BI dashboard](powerbi/dashboard.png)

**Power BI:** open [`powerbi/ER Wait Time Dashboard.pbip`](powerbi/ER%20Wait%20Time%20Dashboard.pbip) in Power BI Desktop and click **Refresh**. The numbers are embedded in the file, so it needs no data download or connection.

---

## Key findings

### 1. Nurse workload drives both wait and satisfaction
| Patients per nurse | Visits | Avg total wait | Avg satisfaction (1–5) |
|---|---|---|---|
| 1 | 637 | 16 min | **4.45** |
| 2 | 605 | 21 min | 4.30 |
| 3 | 1,323 | 64 min | 2.92 |
| 4 | 1,800 | 107 min | 2.14 |
| 5 | 635 | 172 min | **1.11** |

Wait time and satisfaction are tightly linked (correlation **−0.87**), and nurse load is the main driver of wait (**+0.69**). The big jump happens between 2 and 3 patients per nurse, where average wait triples.

I would hold peak hours to 2 patients per nurse.

### 2. More specialists and beds don't reduce waits
Specialist availability (correlation **0.01**) and facility size (**0.00**) have no relationship with wait time, so extra specialists or beds would not shorten these waits.

### 3. Monday is the bottleneck
Average wait is **101.6 min on Monday** against **66.6 min on Sunday** (+53%), with only 6% more visits (768 vs 725). Friday is second (90.4 min). Arrivals barely change, so the extra wait comes from staffing.

Moving nursing hours from the weekend to Monday and Friday is the obvious test.

### 4. Critical patients are fastest, but still often miss target
| Urgency | Visits | Avg time to clinician | Over target* | Left without being seen |
|---|---|---|---|---|
| Critical | 1,242 | 12.3 min | **56.3%** (>10 min) | 0.0% |
| High | 1,245 | 26.5 min | 32.1% (>30 min) | 0.0% |
| Medium | 1,291 | 52.7 min | 29.6% (>60 min) | 4.3% |
| Low | 1,222 | 90.5 min | 16.1% (>120 min) | **16.2%** |

\*Targets are illustrative triage-style thresholds set in the script; adjust them to local standards.

Triage ordering works, but more than half of critical patients wait over 10 minutes for a clinician, and one in six low-urgency patients leaves without being seen.

A fast-track lane for low-urgency cases and a dedicated clinician for critical arrivals would target both problems.

### 5. The five hospitals perform the same
All five hospitals average 81–83 min wait and 2.73–2.81 satisfaction. The differences sit inside each hospital's shifts, so ranking hospitals against each other would tell a manager nothing.

---

## Repository structure
```
ER-Wait-Time-Analysis/
├── Wait Time & Operations Analysis.sql   # all queries in one script
├── sql/                                  # same work split by topic (01–08)
├── analysis/verify_findings.py           # DuckDB: reproduces every README number
├── insights/                             # detailed_findings.md + verified_output.txt
├── data/data_dictionary.md
└── documentation/query_index.md
```

## How to reproduce
```
pip install duckdb
python analysis/verify_findings.py path/to/er_wait_times.csv
```
For the T-SQL version, import the CSV into SQL Server as `[ER wait Time Dataset$]` and run `sql/01` to `08` in order.

## SQL techniques used
CTEs, window functions (ranking, percent of total), `PERCENTILE_CONT`, z-score anomaly checks, conditional aggregation against service-level targets, correlation analysis.

---

**Analyst:** Isuekebho Excel · [GitHub](https://github.com/XLHNT)
Other projects: [Credit Risk](https://github.com/XLHNT/credit-risk-analysis) · [MTN Nigeria Churn](https://github.com/XLHNT/MTN-Nigeria-Customer-Churn-Analysis) · [Global Cancer Analysis](https://github.com/XLHNT/GLOBAL-CANCER-ANALYSIS)

MIT License.
