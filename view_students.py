import tkinter as tk
from tkinter import ttk
import sqlite3


# ================= DATABASE =================

def load_students():

    connection = sqlite3.connect("attendance.db")
    cursor = connection.cursor()

    cursor.execute("""
    SELECT id, name, roll_no
    FROM students
    ORDER BY id
    """)

    students = cursor.fetchall()

    connection.close()

    return students


# ================= REFRESH =================

def refresh_table():

    for item in table.get_children():
        table.delete(item)

    students = load_students()

    for student in students:
        table.insert(
            "",
            "end",
            values=student
        )

    count_label.config(
        text=f"Total Registered Students: {len(students)}"
    )


# ================= CLOSE =================

def close_window():

    root.destroy()


# ================= WINDOW =================

root = tk.Tk()

root.title("Registered Students")

root.geometry("750x560")

root.resizable(False, False)

root.configure(
    bg="#0F172A"
)


# ================= TITLE =================

title = tk.Label(
    root,
    text="REGISTERED STUDENTS",
    font=("Arial", 24, "bold"),
    fg="#38BDF8",
    bg="#0F172A"
)

title.pack(
    pady=(25, 3)
)


subtitle = tk.Label(
    root,
    text="Smart Attendance System",
    font=("Arial", 11),
    fg="#94A3B8",
    bg="#0F172A"
)

subtitle.pack(
    pady=(0, 18)
)


# ================= BUTTONS =================

button_frame = tk.Frame(
    root,
    bg="#0F172A"
)

button_frame.pack(
    pady=(0, 15)
)


refresh_button = tk.Button(
    button_frame,
    text="REFRESH",
    font=("Arial", 10, "bold"),
    fg="white",
    bg="#3B82F6",
    activebackground="#2563EB",
    activeforeground="white",
    relief="flat",
    width=15,
    height=2,
    cursor="hand2",
    command=refresh_table
)

refresh_button.pack(
    side="left",
    padx=8
)


close_button = tk.Button(
    button_frame,
    text="CLOSE",
    font=("Arial", 10, "bold"),
    fg="white",
    bg="#EF4444",
    activebackground="#DC2626",
    activeforeground="white",
    relief="flat",
    width=15,
    height=2,
    cursor="hand2",
    command=close_window
)

close_button.pack(
    side="left",
    padx=8
)


# ================= TABLE FRAME =================

table_frame = tk.Frame(
    root,
    bg="#1E293B"
)

table_frame.pack(
    padx=30,
    pady=5
)


# ================= TABLE STYLE =================

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background="#1E293B",
    foreground="white",
    fieldbackground="#1E293B",
    rowheight=38,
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
    "ID",
    "Name",
    "Roll No"
)


table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=8
)


table.heading(
    "ID",
    text="Student ID"
)

table.heading(
    "Name",
    text="Student Name"
)

table.heading(
    "Roll No",
    text="Roll No."
)


table.column(
    "ID",
    width=130,
    anchor="center"
)

table.column(
    "Name",
    width=300,
    anchor="center"
)

table.column(
    "Roll No",
    width=200,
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
    text="Total Registered Students: 0",
    font=("Arial", 11, "bold"),
    fg="#F8FAFC",
    bg="#0F172A"
)

count_label.pack(
    pady=15
)


# ================= LOAD DATA =================

refresh_table()


# ================= START =================

root.mainloop()
