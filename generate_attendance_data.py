"""
generate_attendance_data.py
----------------------------
EduAttend: Student Attendance Analysis System
This script generates:
  1. students_demographics.csv  — 100 student profiles
  2. attendance_records.sql     — MySQL schema + 100+ realistic attendance log inserts

Run this script ONCE before launching the Streamlit app.
"""

import csv
import random
from datetime import date, timedelta

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
TOTAL_STUDENTS = 100
START_STUDENT_ID = 1001

# School working days range (academic year)
ACADEMIC_START = date(2024, 6, 1)
ACADEMIC_END   = date(2025, 3, 31)

# Class sections
GRADES = ["10-A", "10-B", "11-A", "11-B", "12-A", "12-B"]

# Subjects taught across grades
SUBJECTS = ["MATH101", "ENG201", "SCI301", "HIN401", "SST501", "CS601"]

# Attendance status weights (realistic: mostly present)
STATUS_CHOICES = ["Present", "Absent", "Late"]
STATUS_WEIGHTS = [0.78, 0.15, 0.07]

# Reasons for absence or late arrival
ABSENT_REASONS = ["Sick Leave", "Family Event", "Medical Appointment", "No Reason Provided", "Emergency"]
LATE_REASONS   = ["Transport Delay", "Medical Appointment", "Personal Reason"]

# Teacher names
TEACHERS = ["Mrs. Sharma", "Mr. Patel", "Ms. Mehta", "Mr. Iyer", "Mrs. Reddy"]

# First names and last names pools (Indian names)
FIRST_NAMES_MALE   = ["Aarav", "Arjun", "Vivaan", "Aditya", "Vihaan", "Sai", "Karthik",
                       "Rahul", "Rohan", "Dev", "Nikhil", "Manav", "Pranav", "Shreyas",
                       "Yash", "Akash", "Kunal", "Dhruv", "Harsh", "Ankit", "Rishabh",
                       "Gaurav", "Varun", "Mohit", "Siddharth", "Vikram", "Tarun", "Shubham",
                       "Lokesh", "Rajan", "Rajat", "Suresh", "Ramesh", "Naveen", "Deepak",
                       "Tushar", "Samir", "Rohit", "Kabir", "Aman", "Ayaan", "Ishaan",
                       "Neil", "Jay", "Arun", "Manoj", "Neeraj", "Sanjay", "Vinay", "Vijay"]

FIRST_NAMES_FEMALE = ["Aanya", "Aadhya", "Saanvi", "Pari", "Ananya", "Riya", "Divya",
                       "Pooja", "Priya", "Shreya", "Kavya", "Nisha", "Meera", "Sneha",
                       "Swati", "Anjali", "Neha", "Sonali", "Tanvi", "Komal", "Simran",
                       "Ishita", "Kriti", "Mansi", "Deepika", "Radha", "Rekha", "Sunita",
                       "Smita", "Lata", "Geeta", "Seema", "Sapna", "Rani", "Lalita",
                       "Shweta", "Pallavi", "Preeti", "Arpita", "Vandana", "Jyoti", "Usha",
                       "Vinita", "Mamta", "Shalini", "Suman", "Harsha", "Archana", "Manju", "Bharti"]

LAST_NAMES = ["Sharma", "Patel", "Kumar", "Singh", "Reddy", "Nair", "Iyer", "Joshi",
               "Mehta", "Gupta", "Verma", "Mishra", "Rao", "Das", "Malhotra", "Bose",
               "Chopra", "Kaur", "Dubey", "Pandey", "Tiwari", "Agarwal", "Shah", "Soni",
               "Bhat", "Pillai", "Menon", "Rajan", "Naidu", "Choudhary"]

CITIES = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Pune", "Ahmedabad",
           "Kolkata", "Jaipur", "Lucknow", "Nagpur", "Indore", "Bhopal", "Surat", "Chandigarh"]

# ─────────────────────────────────────────────
# Generate working school days (Mon–Sat)
# ─────────────────────────────────────────────
def get_school_days(start: date, end: date) -> list:
    """Return all weekdays (Mon–Sat) between start and end dates."""
    school_days = []
    current = start
    while current <= end:
        if current.weekday() != 6:  # Exclude Sundays
            school_days.append(current)
        current += timedelta(days=1)
    return school_days

# ─────────────────────────────────────────────
# Generate student demographics CSV
# ─────────────────────────────────────────────
def generate_students_csv(filename: str = "students_demographics.csv") -> list:
    """Generate 100 student records and write to CSV. Returns list of student dicts."""
    students = []
    random.seed(42)  # Reproducible data

    used_names = set()
    for i in range(TOTAL_STUDENTS):
        student_id = START_STUDENT_ID + i
        gender = random.choice(["Male", "Female"])

        # Pick unique name
        while True:
            first = random.choice(FIRST_NAMES_MALE if gender == "Male" else FIRST_NAMES_FEMALE)
            last  = random.choice(LAST_NAMES)
            full_name = f"{first} {last}"
            if full_name not in used_names:
                used_names.add(full_name)
                break

        grade    = random.choice(GRADES)
        city     = random.choice(CITIES)
        # Guardian contact: 10-digit number starting with 6-9
        contact  = f"{random.randint(6,9)}{random.randint(100000000, 999999999)}"
        # Enrollment date: sometime in the last 3 years
        enroll_year  = random.choice([2022, 2023, 2024])
        enroll_month = random.randint(1, 12)
        enroll_day   = random.randint(1, 28)
        enroll_date  = date(enroll_year, enroll_month, enroll_day).strftime("%Y-%m-%d")

        students.append({
            "StudentID":       student_id,
            "Name":            full_name,
            "Grade":           grade,
            "Gender":          gender,
            "City":            city,
            "GuardianContact": contact,
            "EnrollmentDate":  enroll_date
        })

    # Write CSV
    with open(filename, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["StudentID", "Name", "Grade", "Gender", "City", "GuardianContact", "EnrollmentDate"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(students)

    print(f"[OK] Generated {filename} -- {len(students)} student records")
    return students

# ─────────────────────────────────────────────
# Generate attendance SQL dump
# ─────────────────────────────────────────────
def generate_attendance_sql(students: list, filename: str = "attendance_records.sql"):
    """
    Generate MySQL-compatible SQL file with:
    - CREATE TABLE statement
    - 100+ INSERT rows mapping student IDs to attendance logs
    """
    random.seed(99)  # Reproducible data
    school_days = get_school_days(ACADEMIC_START, ACADEMIC_END)

    # We'll pick ~3–5 random school days per student to produce ~350–500 records
    # (ensures well above 100 entries)
    all_records = []
    record_id = 1

    for student in students:
        sid = student["StudentID"]
        # Each student gets 3–6 attendance records spread across different dates
        num_records = random.randint(3, 6)
        sampled_days = random.sample(school_days, min(num_records, len(school_days)))

        for record_date in sorted(sampled_days):
            status  = random.choices(STATUS_CHOICES, weights=STATUS_WEIGHTS, k=1)[0]
            subject = random.choice(SUBJECTS)
            teacher = random.choice(TEACHERS)

            # Assign reason based on status
            if status == "Absent":
                reason = random.choice(ABSENT_REASONS)
            elif status == "Late":
                reason = random.choice(LATE_REASONS)
            else:
                reason = "N/A"

            all_records.append({
                "RecordID":   record_id,
                "StudentID":  sid,
                "Date":       record_date.strftime("%Y-%m-%d"),
                "Status":     status,
                "Reason":     reason,
                "SubjectCode": subject,
                "MarkedBy":   teacher
            })
            record_id += 1

    # Write SQL file
    with open(filename, "w", encoding="utf-8") as f:
        # SQL header comment
        f.write("-- ============================================================\n")
        f.write("-- EduAttend: Student Attendance Analysis System\n")
        f.write("-- MySQL Database Dump\n")
        f.write("-- Generated by generate_attendance_data.py\n")
        f.write("-- ============================================================\n\n")

        # CREATE TABLE statement
        f.write("CREATE DATABASE IF NOT EXISTS eduattend_db;\n")
        f.write("USE eduattend_db;\n\n")
        f.write("DROP TABLE IF EXISTS attendance_records;\n\n")
        f.write("CREATE TABLE attendance_records (\n")
        f.write("    RecordID    INT AUTO_INCREMENT PRIMARY KEY,\n")
        f.write("    StudentID   INT NOT NULL,\n")
        f.write("    Date        DATE NOT NULL,\n")
        f.write("    Status      VARCHAR(10) NOT NULL,\n")
        f.write("    Reason      VARCHAR(100) DEFAULT 'N/A',\n")
        f.write("    SubjectCode VARCHAR(20),\n")
        f.write("    MarkedBy    VARCHAR(50)\n")
        f.write(");\n\n")

        # INSERT statements (batched for efficiency)
        f.write("-- ── INSERT Records ──────────────────────────────────────────\n")
        batch_size = 20
        for i in range(0, len(all_records), batch_size):
            batch = all_records[i:i+batch_size]
            f.write("INSERT INTO attendance_records (RecordID, StudentID, Date, Status, Reason, SubjectCode, MarkedBy) VALUES\n")
            rows = []
            for r in batch:
                row = (f"    ({r['RecordID']}, {r['StudentID']}, '{r['Date']}', "
                       f"'{r['Status']}', '{r['Reason']}', '{r['SubjectCode']}', '{r['MarkedBy']}')")
                rows.append(row)
            f.write(",\n".join(rows))
            f.write(";\n\n")

        # Sample SQL queries section
        f.write("-- ── Sample SQL Queries ──────────────────────────────────────\n\n")
        f.write("-- 1. Students absent more than 3 times\n")
        f.write("-- SELECT StudentID, COUNT(*) AS AbsenceCount\n")
        f.write("-- FROM attendance_records WHERE Status = 'Absent'\n")
        f.write("-- GROUP BY StudentID HAVING AbsenceCount > 3 ORDER BY AbsenceCount DESC;\n\n")
        f.write("-- 2. Daily attendance summary\n")
        f.write("-- SELECT Date, Status, COUNT(*) AS Total\n")
        f.write("-- FROM attendance_records GROUP BY Date, Status ORDER BY Date;\n\n")
        f.write("-- 3. Subject-wise absenteeism\n")
        f.write("-- SELECT SubjectCode, COUNT(*) AS AbsentCount\n")
        f.write("-- FROM attendance_records WHERE Status = 'Absent' GROUP BY SubjectCode;\n\n")
        f.write("-- 4. All late records with reason\n")
        f.write("-- SELECT StudentID, Date, Reason FROM attendance_records\n")
        f.write("-- WHERE Status = 'Late' ORDER BY Date DESC;\n")

    print(f"[OK] Generated {filename} -- {len(all_records)} attendance records")
    return all_records

# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  EduAttend — Data Generator")
    print("=" * 50)
    students = generate_students_csv("students_demographics.csv")
    records  = generate_attendance_sql(students, "attendance_records.sql")
    print(f"[OK] All done! Total records generated: {len(records)}")
    print("    -> students_demographics.csv")
    print("    -> attendance_records.sql")
    print("\nYou can now run: streamlit run app.py")
