
import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os
import sqlite3
from datetime import datetime


# ==============================
# COLORS
# ==============================

BG_COLOR = "#0B1120"
CARD_COLOR = "#1E293B"
CARD2_COLOR = "#243247"

TITLE_COLOR = "#38BDF8"
TEXT_COLOR = "#F8FAFC"
SUBTEXT_COLOR = "#94A3B8"

GREEN = "#22C55E"
BLUE = "#3B82F6"
PURPLE = "#8B5CF6"
ORANGE = "#F59E0B"
RED = "#EF4444"


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# CUDA / cuDNN DLL PATH
CUDNN_BIN = os.path.join(
    sys.prefix,
    "Lib",
    "site-packages",
    "nvidia",
    "cudnn",
    "bin"
)

if os.path.isdir(CUDNN_BIN):
    if CUDNN_BIN.lower() not in os.environ.get("PATH", "").lower().split(os.pathsep):
        os.environ["PATH"] = CUDNN_BIN + os.pathsep + os.environ.get("PATH", "")

DATABASE_PATH = os.path.join(BASE_DIR, "attendance.db")

# ==============================
# GET LIVE STATISTICS
# ==============================

def get_statistics():

    try:

        connection = sqlite3.connect(DATABASE_PATH)
        cursor = connection.cursor()

        today = datetime.now().strftime("%Y-%m-%d")

        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance")
        total_attendance = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE date = ?
        """, (today,))

        today_present = cursor.fetchone()[0]

        today_absent = max(0, total_students - today_present)

        attendance_percentage = (
            (today_present / total_students) * 100
            if total_students > 0 else 0
        )

        connection.close()

        return (
            total_students,
            total_attendance,
            today_present,
            today_absent,
            attendance_percentage
        )

    except Exception as e:

        print("Statistics error:", e)
        return (0, 0, 0, 0, 0)


# ==============================
# UPDATE STATISTICS
# ==============================

def update_statistics():

    (
        total_students,
        total_attendance,
        today_present,
        today_absent,
        percentage
    ) = get_statistics()

    students_value.config(text=str(total_students))
    attendance_value.config(text=str(total_attendance))
    present_value.config(text=str(today_present))
    absent_value.config(text=str(today_absent))

    percentage_value.config(
        text=f"Today's Attendance: {percentage:.1f}%"
    )

    current_date.config(
        text=datetime.now().strftime("%d %B %Y")
    )

    root.after(5000, update_statistics)


# ==============================
# MANUAL REFRESH
# ==============================

def refresh_dashboard():

    (
        total_students,
        total_attendance,
        today_present,
        today_absent,
        percentage
    ) = get_statistics()

    students_value.config(text=str(total_students))
    attendance_value.config(text=str(total_attendance))
    present_value.config(text=str(today_present))
    absent_value.config(text=str(today_absent))

    percentage_value.config(
        text=f"Today's Attendance: {percentage:.1f}%"
    )

    current_date.config(
        text=datetime.now().strftime("%d %B %Y")
    )


# ==============================
# RUN PROGRAM
# ==============================

def run_program(filename):

    filepath = os.path.join(BASE_DIR, filename)

    if not os.path.exists(filepath):

        messagebox.showerror(
            "File Not Found",
            f"Could not find {filename}"
        )

        return

    try:

        subprocess.Popen(
            [sys.executable, filepath],
            cwd=BASE_DIR
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Could not start {filename}\n\n{e}"
        )


# ==============================
# EXIT
# ==============================

def exit_program():

    if messagebox.askyesno(
        "Exit",
        "Are you sure you want to exit?"
    ):
        root.destroy()


# ==============================
# BUTTON HOVER
# ==============================

def on_enter(event, color):
    event.widget.config(bg=color)


def on_leave(event, color):
    event.widget.config(bg=color)


# ==============================
# CREATE STATISTICS CARD
# ==============================

def create_stat_card(parent, title, value_color):

    card = tk.Frame(
        parent,
        bg=CARD2_COLOR,
        width=145,
        height=100
    )

    card.pack(side="left", padx=5)
    card.pack_propagate(False)

    tk.Label(
        card,
        text=title,
        font=("Arial", 9, "bold"),
        fg=SUBTEXT_COLOR,
        bg=CARD2_COLOR
    ).pack(pady=(15, 5))

    value_label = tk.Label(
        card,
        text="0",
        font=("Arial", 25, "bold"),
        fg=value_color,
        bg=CARD2_COLOR
    )

    value_label.pack()

    return value_label


# ==============================
# CREATE DASHBOARD BUTTON
# ==============================

def create_button(parent, text, color, command):

    button = tk.Button(
        parent,
        text=text,
        font=("Arial", 11, "bold"),
        fg="white",
        bg=color,
        activeforeground="white",
        activebackground=color,
        relief="flat",
        bd=0,
        width=36,
        height=2,
        cursor="hand2",
        command=command
    )

    button.pack(pady=7)

    button.bind(
        "<Enter>",
        lambda event: on_enter(event, color)
    )

    button.bind(
        "<Leave>",
        lambda event: on_leave(event, color)
    )

    return button


# ==============================
# MAIN WINDOW
# ==============================

root = tk.Tk()

root.title("Smart Attendance System")
root.geometry("760x950")
root.resizable(True, True)
root.configure(bg=BG_COLOR)

root.state("zoomed")

# ==============================
# HEADER
# ==============================

header = tk.Frame(root, bg=BG_COLOR)
header.pack(fill="x", pady=(20, 4))

tk.Label(
    header,
    text="SMART ATTENDANCE",
    font=("Arial", 29, "bold"),
    fg=TITLE_COLOR,
    bg=BG_COLOR
).pack()

tk.Label(
    header,
    text="Face Recognition Based Attendance System",
    font=("Arial", 12),
    fg=SUBTEXT_COLOR,
    bg=BG_COLOR
).pack(pady=(5, 0))


# ==============================
# STATUS BAR
# ==============================

status_frame = tk.Frame(
    root,
    bg=CARD2_COLOR,
    width=680,
    height=48
)

status_frame.pack(pady=(12, 8))
status_frame.pack_propagate(False)

tk.Label(
    status_frame,
    text="●  SYSTEM STATUS",
    font=("Arial", 10, "bold"),
    fg=SUBTEXT_COLOR,
    bg=CARD2_COLOR
).pack(side="left", padx=20)

tk.Label(
    status_frame,
    text="READY",
    font=("Arial", 11, "bold"),
    fg=GREEN,
    bg=CARD2_COLOR
).pack(side="right", padx=20)


# ==============================
# STATISTICS
# ==============================

stats_frame = tk.Frame(root, bg=BG_COLOR)
stats_frame.pack(pady=(5, 8))

students_value = create_stat_card(
    stats_frame, "TOTAL STUDENTS", BLUE
)

present_value = create_stat_card(
    stats_frame, "PRESENT TODAY", GREEN
)

absent_value = create_stat_card(
    stats_frame, "ABSENT TODAY", RED
)

attendance_value = create_stat_card(
    stats_frame, "TOTAL RECORDS", PURPLE
)


# ==============================
# ATTENDANCE PERCENTAGE
# ==============================

percentage_value = tk.Label(
    root,
    text="Today's Attendance: 0.0%",
    font=("Arial", 13, "bold"),
    fg=GREEN,
    bg=BG_COLOR
)

percentage_value.pack(pady=(2, 8))


# ==============================
# MAIN DASHBOARD CARD
# ==============================

card = tk.Frame(
    root,
    bg=CARD_COLOR,
    width=680,
    height=505
)

card.pack(pady=5)
card.pack_propagate(False)


tk.Label(
    card,
    text="PROJECT DASHBOARD",
    font=("Arial", 18, "bold"),
    fg=TEXT_COLOR,
    bg=CARD_COLOR
).pack(pady=(18, 2))


tk.Label(
    card,
    text="Manage students, recognition and attendance",
    font=("Arial", 10),
    fg=SUBTEXT_COLOR,
    bg=CARD_COLOR
).pack(pady=(0, 12))


# ==============================
# DASHBOARD BUTTONS
# ==============================

create_button(
    card,
    "REGISTER STUDENT",
    BLUE,
    lambda: run_program("register_student.py")
)

create_button(
    card,
    "START ATTENDANCE - INSIGHTFACE",
    GREEN,
    lambda: run_program("recognize_insightface.py")
)

create_button(
    card,
    "VIEW ATTENDANCE RECORDS",
    ORANGE,
    lambda: run_program("view_attendance.py")
)

create_button(
    card,
    "VIEW REGISTERED STUDENTS",
    ORANGE,
    lambda: run_program("view_students.py")
)

create_button(
    card,
    "EXPORT ATTENDANCE REPORT",
    BLUE,
    lambda: run_program("export_attendance.py")
)


# ==============================
# REFRESH BUTTON
# ==============================

refresh_button = tk.Button(
    card,
    text="↻  REFRESH STATISTICS",
    font=("Arial", 10, "bold"),
    fg=TEXT_COLOR,
    bg="#475569",
    activebackground="#64748B",
    activeforeground=TEXT_COLOR,
    relief="flat",
    bd=0,
    width=25,
    height=1,
    cursor="hand2",
    command=refresh_dashboard
)

refresh_button.pack(pady=(8, 4))


# ==============================
# EXIT BUTTON
# ==============================

create_button(
    card,
    "EXIT APPLICATION",
    RED,
    exit_program
)


# ==============================
# FOOTER
# ==============================

footer_frame = tk.Frame(root, bg=BG_COLOR)

footer_frame.pack(fill="x", pady=(5, 3))

tk.Label(
    footer_frame,
    text="Python  •  OpenCV  •  InsightFace  •  SQLite",
    font=("Arial", 10),
    fg=SUBTEXT_COLOR,
    bg=BG_COLOR
).pack()

current_date = tk.Label(
    footer_frame,
    text=datetime.now().strftime("%d %B %Y"),
    font=("Arial", 9),
    fg="#64748B",
    bg=BG_COLOR
)

current_date.pack(pady=(2, 0))


# ==============================
# START LIVE STATISTICS
# ==============================

refresh_dashboard()
root.after(5000, update_statistics)


# ==============================
# START APPLICATION
# ==============================

root.mainloop()
