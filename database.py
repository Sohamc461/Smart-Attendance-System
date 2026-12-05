import sqlite3
from datetime import datetime

DATABASE_NAME = "attendance.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        roll_no TEXT NOT NULL UNIQUE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        UNIQUE(student_id, date)
    )
    """)

    cursor.execute("""
    INSERT OR IGNORE INTO students (id, name, roll_no)
    VALUES (?, ?, ?)
    """, (1, "Soham Chatterjee", "036"))

    connection.commit()
    connection.close()


def get_student(student_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, name, roll_no FROM students WHERE id = ?",
        (student_id,)
    )

    student = cursor.fetchone()
    connection.close()

    return student


def mark_attendance(student_id):

    connection = get_connection()
    cursor = connection.cursor()

    student = get_student(student_id)

    if student is None:
        connection.close()
        return "UNKNOWN_STUDENT"

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    cursor.execute("""
    INSERT OR IGNORE INTO attendance
    (student_id, date, time)
    VALUES (?, ?, ?)
    """, (student_id, date, time))

    if cursor.rowcount == 1:
        result = "MARKED"
    else:
        result = "ALREADY_MARKED"

    connection.commit()
    connection.close()

    return result


initialize_database()

print("Database setup completed successfully!")