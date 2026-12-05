
import cv2
import pickle
import sqlite3
import numpy as np
import threading
import time
import onnxruntime as ort

ort.preload_dlls()

from insightface.app import FaceAnalysis
from database import mark_attendance


# =============== CONFIGURATION ===============

CAMERA_INDEX = 1
SIMILARITY_THRESHOLD = 0.35

DETECTION_SIZE = (320, 320)
RECOGNITION_WIDTH = 256
RECOGNITION_INTERVAL = 1.0

DISPLAY_FPS = 30

# =============================================

cv2.setNumThreads(2)


# Load embeddings
with open("face_embeddings.pkl", "rb") as file:
    stored_embeddings = pickle.load(file)

print("Embeddings loaded!")


# Load students
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("SELECT id, name, roll_no FROM students")

students = {
    row[0]: {"name": row[1], "roll_no": row[2]}
    for row in cursor.fetchall()
}

conn.close()


# Prepare embeddings
known_embeddings = {}

for student_id, embedding in stored_embeddings.items():

    student_id = int(student_id)

    if student_id in students:

        embedding = np.asarray(embedding, dtype=np.float32)
        norm = np.linalg.norm(embedding)

        if norm == 0:
            continue

        known_embeddings[student_id] = embedding / norm

if not known_embeddings:
    raise RuntimeError("No registered embeddings found!")


# Load InsightFace
print("Loading InsightFace on GPU...")

app = FaceAnalysis(
    name="buffalo_l",
    allowed_modules=["detection", "recognition"],
    providers=["CUDAExecutionProvider", "CPUExecutionProvider"]
)

app.prepare(ctx_id=0, det_size=DETECTION_SIZE)

print("InsightFace ready!")

for name, model in app.models.items():
    print(name, ":", model.session.get_providers())


# Shared variables
latest_frame = None
latest_result = []

frame_lock = threading.Lock()
result_lock = threading.Lock()

running = True

# Store attendance status during this session
attendance_status = {}


# Camera thread
def camera_worker():

    global latest_frame, running

    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        print("Camera could not be opened!")
        running = False
        return

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    while running:

        ret, frame = camera.read()

        if not ret:
            time.sleep(0.01)
            continue

        with frame_lock:
            latest_frame = frame

    camera.release()


# Recognition thread
def recognition_worker():

    global latest_result, running

    while running:

        start_time = time.monotonic()

        with frame_lock:
            frame = (
                latest_frame.copy()
                if latest_frame is not None
                else None
            )

        if frame is None:
            time.sleep(0.02)
            continue

        try:

            height, width = frame.shape[:2]

            scale = RECOGNITION_WIDTH / width

            small_frame = cv2.resize(
                frame,
                (RECOGNITION_WIDTH, int(height * scale)),
                interpolation=cv2.INTER_AREA
            )

            inference_start = time.perf_counter()

            faces = app.get(small_frame)

            inference_time = time.perf_counter() - inference_start

            print(
                f"Recognition time: {inference_time:.3f} seconds"
            )

            results = []

            for face in faces:

                x1, y1, x2, y2 = map(int, face.bbox)

                x1 = int(x1 / scale)
                y1 = int(y1 / scale)
                x2 = int(x2 / scale)
                y2 = int(y2 / scale)

                embedding = np.asarray(
                    face.embedding,
                    dtype=np.float32
                )

                norm = np.linalg.norm(embedding)

                if norm == 0:
                    continue

                embedding /= norm

                scores = {
                    student_id: float(np.dot(embedding, known))
                    for student_id, known in known_embeddings.items()
                }

                ranked = sorted(
                    scores.items(),
                    key=lambda item: item[1],
                    reverse=True
                )

                best_id, best_score = ranked[0]

                second_score = (
                    ranked[1][1] if len(ranked) > 1 else 0.0
                )

                margin = best_score - second_score

                if best_score >= SIMILARITY_THRESHOLD:

                    student_name = students[best_id]["name"]

                    # Mark attendance only once per session
                    if best_id not in attendance_status:

                        try:
                            attendance_status[best_id] = (
                                mark_attendance(best_id)
                            )

                        except Exception as e:
                            print("Attendance error:", e)
                            attendance_status[best_id] = "DB_ERROR"

                    status = attendance_status[best_id]

                    if status == "MARKED":
                        label = "ATTENDANCE MARKED: " + student_name

                    elif status == "ALREADY_MARKED":
                        label = "ALREADY PRESENT: " + student_name

                    else:
                        label = "DB ERROR: " + student_name

                    color = (0, 255, 0)

                else:

                    label = "UNKNOWN"
                    color = (0, 0, 255)

                results.append({
                    "box": (x1, y1, x2, y2),
                    "label": label,
                    "color": color,
                    "score": best_score,
                    "margin": margin
                })

            with result_lock:
                latest_result = results

        except Exception as e:
            print("Recognition error:", e)

        elapsed = time.monotonic() - start_time

        time.sleep(max(0, RECOGNITION_INTERVAL - elapsed))


# Start threads
camera_thread = threading.Thread(
    target=camera_worker,
    daemon=True
)

recognition_thread = threading.Thread(
    target=recognition_worker,
    daemon=True
)

camera_thread.start()
recognition_thread.start()

print("Camera running. Press Q to exit.")


# Display loop with FPS limit
frame_interval = 1.0 / DISPLAY_FPS

try:

    while running:

        display_start = time.monotonic()

        with frame_lock:
            frame = (
                latest_frame.copy()
                if latest_frame is not None
                else None
            )

        if frame is None:
            time.sleep(0.01)
            continue

        with result_lock:
            results = latest_result.copy()

        for item in results:

            x1, y1, x2, y2 = item["box"]

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                item["color"],
                2
            )

            # Label position
            label_position = (x1, max(y1 - 25, 25))

            # Black outline
            cv2.putText(
                frame,
                item["label"],
                label_position,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 0, 0),
                4,
                cv2.LINE_AA
            )

            # Main label text
            cv2.putText(
                frame,
                item["label"],
                label_position,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                item["color"],
                2,
                cv2.LINE_AA
            )

            details = (
                f"Similarity: {item['score']:.3f} | "
                f"Margin: {item['margin']:.3f}"
            )

            cv2.putText(
                frame,
                details,
                (x1, min(y2 + 25, frame.shape[0] - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                2,
                cv2.LINE_AA
            )

        cv2.imshow("Smart Attendance - GPU", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        elapsed = time.monotonic() - display_start

        remaining = frame_interval - elapsed

        if remaining > 0:
            time.sleep(remaining)

finally:

    running = False

    camera_thread.join(timeout=2)
    recognition_thread.join(timeout=2)

    cv2.destroyAllWindows()

    print("Recognition system closed.")
