import cv2
import os
import sqlite3
import tkinter as tk
import subprocess
import sys
from tkinter import messagebox


# ================= CONFIGURATION =================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CAMERA_INDEX = 1
DATASET_FOLDER = os.path.join(BASE_DIR, "dataset")
DATABASE_PATH = os.path.join(BASE_DIR, "attendance.db")
EMBEDDINGS_SCRIPT = os.path.join(BASE_DIR, "create_embeddings.py")

TOTAL_IMAGES = 100

os.makedirs(DATASET_FOLDER, exist_ok=True)


# ================= DATABASE =================

def get_db_connection():
    return sqlite3.connect(DATABASE_PATH)


def check_student(student_id, roll_no):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM students WHERE id = ?",
        (student_id,)
    )
    existing_id = cursor.fetchone()

    cursor.execute(
        "SELECT id FROM students WHERE roll_no = ?",
        (roll_no,)
    )
    existing_roll = cursor.fetchone()

    conn.close()

    if existing_id:
        messagebox.showerror(
            "Registration Error",
            "This Student ID is already registered."
        )
        return False

    if existing_roll:
        messagebox.showerror(
            "Registration Error",
            "This Roll Number is already registered."
        )
        return False

    return True


def save_student(student_id, name, roll_no):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO students (id, name, roll_no)
            VALUES (?, ?, ?)
            """,
            (student_id, name, roll_no)
        )

        conn.commit()
        return True

    except sqlite3.Error as error:

        conn.rollback()

        messagebox.showerror(
            "Database Error",
            str(error)
        )

        return False

    finally:
        conn.close()


# ================= DATASET MANAGEMENT =================

def delete_student_dataset(student_id):

    for filename in os.listdir(DATASET_FOLDER):

        if (
            filename.startswith(f"User.{student_id}.")
            and filename.endswith(".jpg")
        ):

            file_path = os.path.join(
                DATASET_FOLDER,
                filename
            )

            try:
                os.remove(file_path)

            except OSError as error:
                print("Could not delete:", file_path, error)


def remove_partial_dataset(student_id):

    delete_student_dataset(student_id)


# ================= FACE CAPTURE =================

def start_capture():

    student_id_text = id_entry.get().strip()
    name = name_entry.get().strip()
    roll_no = roll_entry.get().strip()

    if not student_id_text or not name or not roll_no:

        messagebox.showwarning(
            "Missing Information",
            "Please enter Student ID, Name and Roll No."
        )
        return

    try:
        student_id = int(student_id_text)

        if student_id <= 0:
            raise ValueError

    except ValueError:

        messagebox.showerror(
            "Invalid ID",
            "Student ID must be a positive number."
        )
        return

    if not check_student(student_id, roll_no):
        return

    # Check camera before starting registration.
    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():

        camera.release()

        messagebox.showerror(
            "Camera Error",
            "Could not open DroidCam camera."
        )

        status_label.config(
            text="Camera could not be opened."
        )

        return

    count = 0

    status_label.config(
        text="Starting face capture..."
    )

    root.update()

    print("\nStarting face dataset capture...")
    print("Student:", name)
    print("ID:", student_id)

    try:

        while True:

            ret, frame = camera.read()

            if not ret:
                print("Could not read camera frame.")
                break

            display_frame = frame.copy()

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(80, 80)
            )

            if len(faces) > 0:

                x, y, w, h = max(
                    faces,
                    key=lambda rect: rect[2] * rect[3]
                )

                cv2.rectangle(
                    display_frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    display_frame,
                    f"Capturing: {count}/{TOTAL_IMAGES}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    display_frame,
                    "Keep face visible and move slowly",
                    (20, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )

                if count < TOTAL_IMAGES:

                    filename = os.path.join(
                        DATASET_FOLDER,
                        f"User.{student_id}.{count + 1}.jpg"
                    )

                    if cv2.imwrite(filename, frame):
                        count += 1

            else:

                cv2.putText(
                    display_frame,
                    "Face not detected",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

            cv2.imshow(
                "Face Dataset Capture",
                display_frame
            )

            key = cv2.waitKey(30) & 0xFF

            if key == 27:
                break

            if count >= TOTAL_IMAGES:
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()

    status_label.config(
        text=f"Capture complete: {count} images"
    )

    if count < TOTAL_IMAGES:

        remove_partial_dataset(student_id)

        messagebox.showwarning(
            "Capture Incomplete",
            f"Only {count} images were captured.\n"
            "Registration was cancelled."
        )

        return

    # Save student only after successful capture.
    if not save_student(student_id, name, roll_no):

        remove_partial_dataset(student_id)
        return

    status_label.config(
        text="Generating face embeddings..."
    )

    root.update()

    # Update InsightFace embeddings.
    try:

        result = subprocess.run(
            [sys.executable, EMBEDDINGS_SCRIPT],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            check=True
        )

        print("\nEmbedding generation output:")
        print(result.stdout)

        messagebox.showinfo(
            "Registration Successful",
            f"{name} registered successfully!\n\n"
            f"Student ID: {student_id}\n"
            f"Roll No: {roll_no}\n"
            f"Images captured: {count}\n\n"
            "Face embeddings updated successfully."
        )

        status_label.config(
            text="Registration completed successfully."
        )

    except (subprocess.CalledProcessError, OSError) as error:

        print("Embedding generation error:", error)

        if isinstance(error, subprocess.CalledProcessError):
            print(error.stdout)
            print(error.stderr)

        messagebox.showwarning(
            "Registration Saved",
            "Student and face images were saved successfully.\n"
            "However, embedding generation failed.\n"
            "Please check create_embeddings.py."
        )

        status_label.config(
            text="Student saved. Embedding update needs attention."
        )


# ================= FACE DETECTOR =================

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


# ================= GUI =================

root = tk.Tk()

root.title("Student Registration")
root.geometry("500x430")
root.resizable(False, False)


title_label = tk.Label(
    root,
    text="Student Registration",
    font=("Arial", 20, "bold")
)
title_label.pack(pady=20)


tk.Label(
    root,
    text="Student ID",
    font=("Arial", 11)
).pack()

id_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=30
)
id_entry.pack(pady=5)


tk.Label(
    root,
    text="Student Name",
    font=("Arial", 11)
).pack()

name_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=30
)
name_entry.pack(pady=5)


tk.Label(
    root,
    text="Roll No",
    font=("Arial", 11)
).pack()

roll_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=30
)
roll_entry.pack(pady=5)


start_button = tk.Button(
    root,
    text="START FACE CAPTURE",
    font=("Arial", 12, "bold"),
    command=start_capture,
    width=25,
    height=2
)
start_button.pack(pady=25)


status_label = tk.Label(
    root,
    text="Enter student details to begin.",
    font=("Arial", 10)
)
status_label.pack(pady=10)


root.mainloop()