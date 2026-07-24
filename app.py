"""
Smart Attendance Automation System
-----------------------------------
A simple, no-SQL, file-based (CSV) attendance management app built with Streamlit.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime, date

# ---------------------------------------------------------------------------
# CONFIG & STORAGE (No SQL — plain CSV files act as our "database")
# ---------------------------------------------------------------------------
DATA_DIR = "data"
STUDENTS_FILE = os.path.join(DATA_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(DATA_DIR, "attendance.csv")

os.makedirs(DATA_DIR, exist_ok=True)

STUDENT_COLS = ["roll_no", "name", "class_name"]
ATTENDANCE_COLS = ["date", "time", "roll_no", "name", "class_name", "status"]


def load_csv(path, cols):
    if os.path.exists(path):
        df = pd.read_csv(path, dtype=str)
        for c in cols:
            if c not in df.columns:
                df[c] = ""
        return df[cols]
    return pd.DataFrame(columns=cols)


def save_csv(df, path):
    df.to_csv(path, index=False)


def load_students():
    return load_csv(STUDENTS_FILE, STUDENT_COLS)


def load_attendance():
    return load_csv(ATTENDANCE_FILE, ATTENDANCE_COLS)


# ---------------------------------------------------------------------------
# PAGE SETUP
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Smart Attendance System", page_icon="🗂️", layout="wide")

st.sidebar.title("🗂️ Smart Attendance")
page = st.sidebar.radio(
    "Navigate",
    ["📊 Dashboard", "👤 Manage Students", "✅ Mark Attendance", "📑 Reports"],
)

st.sidebar.markdown("---")
st.sidebar.caption("No SQL backend — data stored in local CSV files under /data")

# ---------------------------------------------------------------------------
# PAGE: DASHBOARD
# ---------------------------------------------------------------------------
if page == "📊 Dashboard":
    st.title("📊 Attendance Dashboard")

    students = load_students()
    attendance = load_attendance()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students", len(students))
    today_str = date.today().isoformat()
    today_att = attendance[attendance["date"] == today_str]
    present_today = (today_att["status"] == "Present").sum()
    col2.metric("Present Today", present_today)
    col3.metric("Total Attendance Records", len(attendance))

    st.markdown("### 📈 Attendance Overview")
    if attendance.empty:
        st.info("No attendance records yet. Go to 'Mark Attendance' to get started.")
    else:
        summary = (
            attendance.groupby(["name", "status"]).size().unstack(fill_value=0)
        )
        st.bar_chart(summary)

        st.markdown("### 🕒 Recent Records")
        st.dataframe(
            attendance.sort_values(["date", "time"], ascending=False).head(10),
            use_container_width=True,
        )

# ---------------------------------------------------------------------------
# PAGE: MANAGE STUDENTS
# ---------------------------------------------------------------------------
elif page == "👤 Manage Students":
    st.title("👤 Manage Students")

    students = load_students()

    with st.form("add_student_form", clear_on_submit=True):
        st.subheader("Add New Student")
        c1, c2, c3 = st.columns(3)
        roll_no = c1.text_input("Roll Number")
        name = c2.text_input("Full Name")
        class_name = c3.text_input("Class / Section")
        submitted = st.form_submit_button("➕ Add Student")

        if submitted:
            if not roll_no or not name:
                st.error("Roll number and name are required.")
            elif roll_no in students["roll_no"].values:
                st.error("A student with this roll number already exists.")
            else:
                new_row = pd.DataFrame(
                    [[roll_no, name, class_name]], columns=STUDENT_COLS
                )
                students = pd.concat([students, new_row], ignore_index=True)
                save_csv(students, STUDENTS_FILE)
                st.success(f"Student '{name}' added successfully.")
                st.rerun()

    st.markdown("### 📋 Student List")
    if students.empty:
        st.info("No students added yet.")
    else:
        st.dataframe(students, use_container_width=True)

        with st.expander("🗑️ Remove a Student"):
            roll_to_delete = st.selectbox(
                "Select Roll Number to Remove", students["roll_no"]
            )
            if st.button("Remove Student"):
                students = students[students["roll_no"] != roll_to_delete]
                save_csv(students, STUDENTS_FILE)
                st.success("Student removed.")
                st.rerun()

# ---------------------------------------------------------------------------
# PAGE: MARK ATTENDANCE
# ---------------------------------------------------------------------------
elif page == "✅ Mark Attendance":
    st.title("✅ Mark Attendance")

    students = load_students()
    attendance = load_attendance()

    if students.empty:
        st.warning("Please add students first from 'Manage Students'.")
    else:
        selected_date = st.date_input("Select Date", value=date.today())
        date_str = selected_date.isoformat()

        already_marked = attendance[attendance["date"] == date_str]["roll_no"].tolist()

        st.markdown(f"### Mark attendance for **{date_str}**")
        st.caption("Choose status for each student, then click Save.")

        status_map = {}
        with st.form("mark_attendance_form"):
            for _, row in students.iterrows():
                default_status = "Present"
                existing = attendance[
                    (attendance["date"] == date_str)
                    & (attendance["roll_no"] == row["roll_no"])
                ]
                if not existing.empty:
                    default_status = existing.iloc[0]["status"]

                status_map[row["roll_no"]] = st.radio(
                    f"{row['name']} ({row['roll_no']}) — {row['class_name']}",
                    ["Present", "Absent", "Late"],
                    index=["Present", "Absent", "Late"].index(default_status),
                    horizontal=True,
                    key=f"status_{row['roll_no']}_{date_str}",
                )

            save_btn = st.form_submit_button("💾 Save Attendance")

        if save_btn:
            # Remove any existing records for this date, then re-insert fresh ones
            attendance = attendance[attendance["date"] != date_str]
            now_time = datetime.now().strftime("%H:%M:%S")

            new_records = []
            for _, row in students.iterrows():
                new_records.append(
                    [
                        date_str,
                        now_time,
                        row["roll_no"],
                        row["name"],
                        row["class_name"],
                        status_map[row["roll_no"]],
                    ]
                )
            new_df = pd.DataFrame(new_records, columns=ATTENDANCE_COLS)
            attendance = pd.concat([attendance, new_df], ignore_index=True)
            save_csv(attendance, ATTENDANCE_FILE)
            st.success(f"Attendance saved for {date_str} ✅")
            st.rerun()

# ---------------------------------------------------------------------------
# PAGE: REPORTS
# ---------------------------------------------------------------------------
elif page == "📑 Reports":
    st.title("📑 Attendance Reports")

    attendance = load_attendance()
    students = load_students()

    if attendance.empty:
        st.info("No attendance data available yet.")
    else:
        st.markdown("### 🔍 Filter Records")
        c1, c2, c3 = st.columns(3)

        classes = ["All"] + sorted(students["class_name"].dropna().unique().tolist())
        class_filter = c1.selectbox("Class", classes)

        names = ["All"] + sorted(attendance["name"].dropna().unique().tolist())
        name_filter = c2.selectbox("Student", names)

        date_range = c3.date_input(
            "Date Range",
            value=(
                pd.to_datetime(attendance["date"]).min(),
                pd.to_datetime(attendance["date"]).max(),
            ),
        )

        filtered = attendance.copy()
        if class_filter != "All":
            filtered = filtered[filtered["class_name"] == class_filter]
        if name_filter != "All":
            filtered = filtered[filtered["name"] == name_filter]
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = date_range
            filtered = filtered[
                (pd.to_datetime(filtered["date"]) >= pd.to_datetime(start))
                & (pd.to_datetime(filtered["date"]) <= pd.to_datetime(end))
            ]

        st.markdown("### 📄 Filtered Records")
        st.dataframe(filtered, use_container_width=True)

        # Per-student summary
        st.markdown("### 📊 Attendance % Summary")
        summary = (
            filtered.groupby("name")["status"]
            .value_counts()
            .unstack(fill_value=0)
        )
        if "Present" not in summary.columns:
            summary["Present"] = 0
        summary["Total"] = summary.sum(axis=1)
        summary["Attendance %"] = (
            (summary["Present"] / summary["Total"] * 100).round(1)
        )
        st.dataframe(summary, use_container_width=True)

        # Download button
        csv_bytes = filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Report as CSV",
            data=csv_bytes,
            file_name="attendance_report.csv",
            mime="text/csv",
        )
