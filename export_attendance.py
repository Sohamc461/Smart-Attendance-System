import sqlite3
import csv
import os
from datetime import datetime

connection = sqlite3.connect("attendance.db")
cursor = connection.cursor()

cursor.execute("""
SELECT
    students.name,
    students.roll_no,
    attendance.date,
    attendance.time
FROM attendance
JOIN students
ON attendance.student_id = students.id
ORDER BY attendance.date DESC, attendance.time DESC
""")

records = cursor.fetchall()

os.makedirs("attendance_records", exist_ok=True)

filename = (
    "attendance_records/Attendance_"
    + datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    + ".csv"
)

with open(filename, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Name",
        "Roll No",
        "Date",
        "Time"
    ])

    writer.writerows(records)

connection.close()

print()
print("======================================")
print("   ATTENDANCE REPORT EXPORTED")
print("======================================")
print("File:", filename)
print("Records:", len(records))
print("======================================")
