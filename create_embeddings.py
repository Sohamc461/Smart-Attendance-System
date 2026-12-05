import cv2
import os
import pickle
import numpy as np
from insightface.app import FaceAnalysis


# ================= CONFIGURATION =================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_FOLDER = os.path.join(BASE_DIR, "dataset")
OUTPUT_FILE = os.path.join(BASE_DIR, "face_embeddings.pkl")


# ================= LOAD EXISTING EMBEDDINGS =================

student_embeddings = {}

if os.path.exists(OUTPUT_FILE):

    try:
        with open(OUTPUT_FILE, "rb") as file:
            student_embeddings = pickle.load(file)

        print("Existing embeddings loaded.")

    except Exception as error:
        print("Could not load existing embeddings:", error)
        raise


# ================= LOAD INSIGHTFACE =================

print("\nLoading InsightFace...")

app = FaceAnalysis(
    name="buffalo_l",
    allowed_modules=["detection", "recognition"],
    providers=["CUDAExecutionProvider", "CPUExecutionProvider"]
)

app.prepare(
    ctx_id=0,
    det_size=(640, 640)
)

print("InsightFace loaded.\n")


# ================= PROCESS DATASET =================

files = os.listdir(DATASET_FOLDER)

student_ids = sorted({
    filename.split(".")[1]
    for filename in files
    if filename.startswith("User.")
    and filename.endswith(".jpg")
})


if not student_ids:
    print("No student images found. Existing embeddings preserved.")
    raise SystemExit


for student_id in student_ids:

    print(f"Processing Student ID {student_id}...")

    embeddings = []

    student_files = [
        filename for filename in files
        if filename.startswith(f"User.{student_id}.")
        and filename.endswith(".jpg")
    ]

    for filename in student_files:

        image_path = os.path.join(
            DATASET_FOLDER,
            filename
        )

        image = cv2.imread(image_path)

        if image is None:
            continue

        faces = app.get(image)

        if len(faces) == 0:
            continue

        face = max(
            faces,
            key=lambda f: f.bbox[2] * f.bbox[3]
        )

        embedding = face.embedding

        norm = np.linalg.norm(embedding)

        if norm == 0:
            continue

        embedding = embedding / norm

        embeddings.append(embedding)

    if len(embeddings) == 0:

        print("  No usable faces found.")
        print("  Existing embedding, if available, will be preserved.")
        continue

    mean_embedding = np.mean(
        embeddings,
        axis=0
    )

    norm = np.linalg.norm(mean_embedding)

    if norm == 0:
        print("  Invalid average embedding. Skipping.")
        continue

    mean_embedding = mean_embedding / norm

    student_embeddings[int(student_id)] = mean_embedding

    print(f"  Images used: {len(embeddings)}")
    print("  Embedding updated successfully.")


# ================= SAVE SAFELY =================

temporary_file = OUTPUT_FILE + ".tmp"

with open(temporary_file, "wb") as file:
    pickle.dump(student_embeddings, file)

os.replace(
    temporary_file,
    OUTPUT_FILE
)


print("\n======================================")
print("Face embedding database updated!")
print("Students:", len(student_embeddings))
print("Saved as:", OUTPUT_FILE)
print("======================================")