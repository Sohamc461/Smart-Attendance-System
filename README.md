# Smart Attendance System Using Face Recognition with Python
<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=18&pause=1500&color=36BCF7&center=true&vCenter=true&width=600&lines=Automated+Attendance+Management;Powered+by+Face+Recognition;Built+with+Python+%26+OpenCV" />
</p>
<p align="center">
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
  </a>
  <a href="https://opencv.org/">
    <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white">
  </a>
  <a href="https://www.sqlite.org/">
    <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white">
  </a>
  <a href="https://github.com/deepinsight/insightface">
    <img src="https://img.shields.io/badge/InsightFace-Face%20Recognition-blue?style=for-the-badge">
  </a>
</p>

## About the Project

The Smart Attendance System is a Python-based desktop application developed to make the attendance process easier and faster using face recognition technology.

The system allows students to register their details and facial data. During attendance, it captures live video through a camera, recognises registered students and automatically records their attendance in an SQLite database.

## Features

- Student registration with name and roll number.
- Facial image capture and embedding generation.
- Real-time face detection and recognition.
- Detection of unknown faces.
- Automatic attendance recording with date and time.
- Prevention of duplicate attendance on the same day.
- View registered students and attendance records.
- Export attendance reports in CSV format.
- Dashboard displaying attendance statistics.

## Technologies Used

- Python
- Tkinter
- OpenCV
- InsightFace
- ONNX Runtime
- SQLite

## Project Structure

The project is organised into separate Python modules for different functions:

- `main.py` – Main application dashboard.
- `database.py` – Database operations.
- `register_student.py` – Student registration.
- `create_embeddings.py` – Facial embedding generation.
- `recognize_insightface.py` – Face recognition.
- `view_attendance.py` – Attendance record display.
- `view_students.py` – Registered student details.
- `export_attendance.py` – CSV report generation.

## Requirements

- Windows operating system.
- Python.
- A webcam or smartphone camera connected through DroidCam.
- Required Python libraries and InsightFace model files.

## Note

This repository contains the project source code. Student facial images, facial embeddings, local databases and personal attendance records are excluded to protect privacy.
