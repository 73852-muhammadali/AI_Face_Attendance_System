
import cv2
import os
import numpy as np

DATASET_PATH = "dataset/student_images"
MODEL_PATH = "trainer"
MODEL_FILE = os.path.join(MODEL_PATH, "face_model.yml")

def train_faces():
    faces = []
    labels = []
    label_names = {}

    if not os.path.exists(DATASET_PATH):
        print("Dataset folder not found!")
        return

    student_folders = os.listdir(DATASET_PATH)

    for student_id in student_folders:
        student_path = os.path.join(DATASET_PATH, student_id)

        if not os.path.isdir(student_path):
            continue

        try:
            label = int(student_id)
        except ValueError:
            print("Invalid student folder:", student_id)
            continue

        label_names[label] = student_id

        for image_name in os.listdir(student_path):
            if not image_name.lower().endswith((".jpg", ".jpeg", ".png")):
                continue

            image_path = os.path.join(student_path, image_name)
            image = cv2.imread(image_path)

            if image is None:
                print("Could not read:", image_path)
                continue

            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray = cv2.resize(gray, (200, 200))

            faces.append(gray)
            labels.append(label)

    if len(faces) == 0:
        print("No face images found!")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(labels, dtype=np.int32))

    os.makedirs(MODEL_PATH, exist_ok=True)
    recognizer.save(MODEL_FILE)

    np.save(os.path.join(MODEL_PATH, "labels.npy"), label_names)

    print("--------------------------------")
    print("FACE TRAINING SUCCESSFUL!")
    print("Students trained:", len(label_names))
    print("Images trained:", len(faces))
    print("Model saved:", MODEL_FILE)
    print("--------------------------------")

if __name__ == "__main__":
    train_faces()
