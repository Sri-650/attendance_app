# 🗂️ Smart Attendance Automation System

**24-Hour National Engineering Challenge — RushHour 2026**

## Team Details

| Field | Details |
|---|---|
| **Team Name** | Phoenix |
| **Entry Pass ID** | RH-0030 |
| **Institution** | Kalasalingam Academy of Research and Education |
| **Event** | RushHour – 24-Hours National Engineering Challenge |
| **Venue** | Sathyabama Institute of Science and Technology |
| **Date** | July 24 – 25, 2026 |

| # | Name | Role | Email | Year | City |
|---|---|---|---|---|---|
| 01 | Revanth V | Team Leader | revanthv0907@gmail.com | IV | Madurai |
| 02 | Naveen | Member | srinaveen5804@gmail.com | IV | Madurai |

---

## 1. Problem Statement

Educational institutions and organizations still rely heavily on manual, paper-based attendance systems. This approach is:
- Time-consuming for faculty/administrators
- Prone to human error and proxy attendance
- Difficult to aggregate into reports or analytics
- Hard to audit or retrieve historically

There is a need for a **lightweight, digital-first attendance system** that removes paperwork, reduces errors, and gives instant visibility into attendance status — without requiring heavy infrastructure like a full database server.

## 2. Solution

The **Smart Attendance Automation System** is a web-based application that digitizes attendance marking, storage, and reporting. Built with **Streamlit** and a **file-based (CSV) storage layer** (no SQL server required), it allows:
- Instant setup with zero database configuration
- Digital attendance marking (Present / Absent / Late) per student, per date
- Automatic record storage and retrieval
- A live dashboard to monitor attendance trends
- Exportable, filterable attendance reports

The system is intentionally simple to deploy and demo within a hackathon setting, while being architected so it can later be extended with QR-code scanning, notifications, and analytics.

---

## 3. Features

- ✅ Add / remove students (roll number, name, class/section)
- ✅ Mark daily attendance with Present / Absent / Late status
- ✅ Idempotent attendance saving (re-marking a date overwrites, not duplicates)
- ✅ Live dashboard with key metrics (total students, present today, total records)
- ✅ Visual attendance summary chart (per student, per status)
- ✅ Filterable reports — by class, student, and date range
- ✅ Per-student attendance percentage calculation
- ✅ One-click CSV export of filtered reports
- ✅ No database installation — pure file-based storage
- ✅ Simple, single-file, hackathon-friendly codebase

**Planned / future features:** QR-code based check-in, email/SMS notifications, role-based login, data analytics dashboards.

---

## 4. Tech Stack

| Layer | Technology |
|---|---|
| Frontend / UI | [Streamlit](https://streamlit.io/) (Python-based reactive web UI) |
| Backend logic | Python 3.9+ |
| Data storage | CSV files via `pandas` (no SQL / no external DB) |
| Data processing | `pandas` |
| Charts | Streamlit native charting (`st.bar_chart`) |
| Deployment | Local / Streamlit Community Cloud / any Python-capable host |

---

## 5. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      Browser (Client)                     │
│              Streamlit-rendered Web Interface              │
└───────────────────────────┬─────────────────────────────┘
                             │  HTTP (Streamlit server)
┌───────────────────────────▼─────────────────────────────┐
│                     Streamlit App (app.py)                │
│  ┌───────────────┐ ┌────────────────┐ ┌────────────────┐ │
│  │   Dashboard    │ │ Manage Students│ │Mark Attendance │ │
│  └───────┬────────┘ └────────┬───────┘ └───────┬────────┘ │
│          │                   │                  │          │
│  ┌───────▼───────────────────▼──────────────────▼───────┐ │
│  │            Data Access Layer (pandas I/O)              │ │
│  └───────────────────────────┬─────────────────────────┘ │
└──────────────────────────────┼───────────────────────────┘
                                │
                  ┌─────────────▼─────────────┐
                  │      /data (CSV store)      │
                  │  students.csv                │
                  │  attendance.csv               │
                  └───────────────────────────────┘
```

No SQL server, ORM, or external database is used — `pandas` reads/writes CSV files directly, which act as flat-file tables.

---

## 6. Detailed Workflow

1. **Student Onboarding** — Admin/faculty adds students via "Manage Students" (roll no, name, class). Data is appended to `students.csv`.
2. **Attendance Marking** — On "Mark Attendance," the app loads the student roster and lets the user set a status (Present/Absent/Late) per student for a selected date. On save, any existing records for that date are replaced with the new set (prevents duplicates).
3. **Data Persistence** — Every save operation writes the updated DataFrame back to `attendance.csv`, so data persists across sessions/restarts.
4. **Dashboard Refresh** — The Dashboard page re-reads both CSVs on every load, computing live metrics (total students, present-today count, total records) and a per-student status chart.
5. **Reporting** — The Reports page lets the user filter records by class, student, and date range, computes attendance percentage per student, and offers a CSV download of the filtered view.

```
Add Student → Select Date → Mark Status (per student) → Save
     │                                                     │
     ▼                                                     ▼
students.csv                                      attendance.csv
     │                                                     │
     └───────────────► Dashboard / Reports ◄───────────────┘
                     (read, aggregate, filter, export)
```

---

## 7. Folder Structure

```
attendance_app/
├── app.py              # Main Streamlit application (all pages/logic)
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation (this file)
└── data/                # Auto-created on first run — CSV data store
    ├── students.csv     # Student roster
    └── attendance.csv   # Attendance records
```

---

## 8. Installation & Usage Guide

### Prerequisites
- Python 3.9 or higher
- pip

### Steps
```bash
# 1. Unzip / clone the project
cd attendance_app

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`. If not, open the URL printed in the terminal.

### Usage
1. Go to **Manage Students** → add each student's roll no, name, and class.
2. Go to **Mark Attendance** → pick a date → set status per student → **Save Attendance**.
3. Go to **Dashboard** → view live counts and charts.
4. Go to **Reports** → filter by class/student/date range → download CSV.

---

## 9. Data Storage Documentation (No SQL / No External DB)

Since this project intentionally avoids a SQL backend, all "tables" are flat CSV files managed through `pandas`.

**`students.csv`**
| Column | Type | Description |
|---|---|---|
| roll_no | string | Unique student identifier |
| name | string | Student's full name |
| class_name | string | Class / section |

**`attendance.csv`**
| Column | Type | Description |
|---|---|---|
| date | string (YYYY-MM-DD) | Date of the attendance record |
| time | string (HH:MM:SS) | Time the record was saved |
| roll_no | string | Links to `students.csv` |
| name | string | Student's full name (denormalized for easy reporting) |
| class_name | string | Class / section |
| status | string | `Present`, `Absent`, or `Late` |

Records are uniquely identified by the combination of `(date, roll_no)`; re-saving a date's attendance replaces the prior rows for that date rather than duplicating them.

---

## 10. AI/ML Workflow

Not applicable in the current version — this release focuses on core digitization of attendance workflows. Analytics such as attendance-pattern prediction or anomaly detection are listed under Future Scope.

## 11. Hardware Components

Not applicable — this is a purely software (web application) solution and does not use external hardware, sensors, or circuits in the current version. (QR/biometric hardware integration is a potential future extension, see Section 14.)

---

## 12. Security Measures

- Local, file-based storage keeps data on the host machine rather than exposing it to a shared external database.
- Input validation on the "Add Student" form (empty fields and duplicate roll numbers are rejected).
- Recommended for production hardening (future work): authentication/role-based access, HTTPS deployment, CSV file permission restrictions, and input sanitization for exported reports.

## 13. Testing & Performance

- **Manual functional testing** performed for: adding/removing students, marking attendance for multiple dates, verifying idempotent overwrite behavior, dashboard metric accuracy, and report filtering/export.
- **Startup smoke test** — verified the app boots cleanly via `streamlit run app.py` with no runtime errors.
- **Performance** — since storage is CSV-based via `pandas`, the app is well-suited for small-to-medium datasets (class/department scale). For larger institution-wide scale, migrating to a proper database is recommended (see Future Scope).

---

## 14. Challenges Faced & Future Scope

**Challenges faced:**
- Designing an idempotent attendance-save mechanism (avoiding duplicate rows per date) using only flat-file storage.
- Keeping the UI simple and single-page-navigable within a 24-hour hackathon timeframe.

**Future scope:**
- QR-code based check-in/check-out for faster marking
- Automated email/SMS notifications for absentees
- Role-based login (Admin / Faculty / Student views)
- Advanced analytics (attendance trends, defaulter prediction)
- Migration path to a proper database (PostgreSQL/MongoDB) for institution-scale deployments
- Mobile-friendly / native app version

---

## 15. Demo Screenshots / Video

_Add links/screenshots here after recording your demo, e.g.:_
- 🎥 Demo Video: `<link>`
- 🖼️ Screenshots: `<link or embedded images>`

---

## 16. References

- Streamlit Documentation — https://docs.streamlit.io/
- pandas Documentation — https://pandas.pydata.org/docs/
- Python Documentation — https://docs.python.org/3/
