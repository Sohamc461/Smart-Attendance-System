import tkinter as tk
from tkinter import ttk
import sqlite3


# ================= LOAD ATTENDANCE =================

def load_attendance(roll_no=""):

    connection = sqlite3.connect("attendance.db")
    cursor = connection.cursor()

    if roll_no == "":

        cursor.execute("""
        SELECT
            students.name,
            students.roll_no,
            attendance.date,
            attendance.time
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        ORDER BY attendance.date DESC,
                 attendance.time DESC
        """)

    else:

        cursor.execute("""
        SELECT
            students.name,
            students.roll_no,
            attendance.date,
            attendance.time
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        WHERE students.roll_no = ?
        ORDER BY attendance.date DESC,
                 attendance.time DESC
        """, (roll_no,))

    records = cursor.fetchall()

    connection.close()

    return records


# ================= DISPLAY RECORDS =================

def display_records(records):

    for item in table.get_children():
        table.delete(item)

    for record in records:

        table.insert(
            "",
            "end",
            values=record
        )

    count_label.config(
        text=f"Total Attendance Records: {len(records)}"
    )


# ================= SHOW ALL =================

def show_all():

    search_entry.delete(
        0,
        tk.END
    )

    records = load_attendance()

    display_records(records)


# ================= SEARCH =================

def search_attendance():

    roll_no = search_entry.get().strip()

    if roll_no == "":

        show_all()

        return

    records = load_attendance(
        roll_no
    )

    display_records(records)


# ================= CLOSE =================

def close_window():

    root.destroy()


# ================= WINDOW =================

root = tk.Tk()

root.title("Attendance Records")

root.geometry("900x650")

root.resizable(False, False)

root.configure(
    bg="#0F172A"
)


# ================= TITLE =================

title = tk.Label(
    root,
    text="ATTENDANCE RECORDS",
    font=("Arial", 24, "bold"),
    fg="#38BDF8",
    bg="#0F172A"
)

title.pack(
    pady=(20, 2)
)


subtitle = tk.Label(
    root,
    text="Smart Attendance System",
    font=("Arial", 11),
    fg="#94A3B8",
    bg="#0F172A"
)

subtitle.pack(
    pady=(0, 15)
)


# ================= SEARCH FRAME =================

search_frame = tk.Frame(
    root,
    bg="#0F172A"
)

search_frame.pack(
    pady=8
)


search_label = tk.Label(
    search_frame,
    text="Search by Roll No.:",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#0F172A"
)

search_label.pack(
    side="left",
    padx=5
)


search_entry = tk.Entry(
    search_frame,
    font=("Arial", 12),
    width=20
)

search_entry.pack(
    side="left",
    padx=8
)


search_button = tk.Button(
    search_frame,
    text="SEARCH",
    font=("Arial", 10, "bold"),
    fg="white",
    bg="#3B82F6",
    activebackground="#2563EB",
    activeforeground="white",
    relief="flat",
    width=12,
    height=2,
    cursor="hand2",
    command=search_attendance
)

search_button.pack(
    side="left",
    padx=5
)


show_all_button = tk.Button(
    search_frame,
    text="SHOW ALL",
    font=("Arial", 10, "bold"),
    fg="white",
    bg="#8B5CF6",
    activebackground="#7C3AED",
    activeforeground="white",
    relief="flat",
    width=12,
    height=2,
    cursor="hand2",
    command=show_all
)

show_all_button.pack(
    side="left",
    padx=5
)


# ================= TABLE FRAME =================

table_frame = tk.Frame(
    root,
    bg="#1E293B"
)

table_frame.pack(
    padx=25,
    pady=15
)


# ================= TABLE STYLE =================

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background="#1E293B",
    foreground="white",
    fieldbackground="#1E293B",
    rowheight=36,
    font=("Arial", 11)
)

style.configure(
    "Treeview.Heading",
    background="#334155",
    foreground="white",
    font=("Arial", 11, "bold"),
    padding=8
)

style.map(
    "Treeview",
    background=[
        ("selected", "#2563EB")
    ],
    foreground=[
        ("selected", "white")
    ]
)


# ================= TABLE =================

columns = (
    "Name",
    "Roll No",
    "Date",
    "Time"
)

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=9
)


table.heading(
    "Name",
    text="Student Name"
)

table.heading(
    "Roll No",
    text="Roll No."
)

table.heading(
    "Date",
    text="Date"
)

table.heading(
    "Time",
    text="Time"
)


table.column(
    "Name",
    width=300,
    anchor="center"
)

table.column(
    "Roll No",
    width=160,
    anchor="center"
)

table.column(
    "Date",
    width=180,
    anchor="center"
)

table.column(
    "Time",
    width=180,
    anchor="center"
)


table.pack(
    side="left",
    padx=10,
    pady=10
)


# ================= SCROLLBAR =================

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)

scrollbar.pack(
    side="right",
    fill="y",
    pady=10
)

table.configure(
    yscrollcommand=scrollbar.set
)


# ================= COUNT =================

count_label = tk.Label(
    root,
    text="Total Attendance Records: 0",
    font=("Arial", 11, "bold"),
    fg="#F8FAFC",
    bg="#0F172A"
)

count_label.pack(
    pady=(0, 10)
)


# ================= CLOSE =================

close_button = tk.Button(
    root,
    text="CLOSE",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#EF4444",
    activebackground="#DC2626",
    activeforeground="white",
    relief="flat",
    width=18,
    height=2,
    cursor="hand2",
    command=close_window
)

close_button.pack(
    pady=5
)


# ================= LOAD DATA =================

show_all()


# ================= START =================

root.mainloop()
