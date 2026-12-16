
import cv2
import os
import sqlite3
from datetime import datetime

MODEL_FILE = "trainer/face_model.yml"
DATABASE = "attendance.db"
LABELS_FILE = "trainer/labels.npy"

def mark_attendance(student_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    try:
        cursor.execute("""
            INSERT INTO attendance (student_id, date, time, status)
            VALUES (?, ?, ?, 'Present')
        """, (student_id, today, current_time))

        conn.commit()
        print("Attendance marked:", student_id, current_time)
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def recognize_faces():
    if not os.path.exists(MODEL_FILE):
        print("Face model not found! Run face_train.py first.")
        return

    if not os.path.exists(LABELS_FILE):
        print("Labels file not found! Run face_train.py first.")
        return

    labels = np.load(LABELS_FILE, allow_pickle=True).item()

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_FILE)

    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Unable to open webcam!")
        return

    recognized_today = set()

    print("Face Recognition Started!")
    print("Press Q to quit.")

    while True:
        ret, frame = camera.read()

        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = detector.detectMultiScale(
            gray, scaleFactor=1.3, minNeighbors=5, minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            face = cv2.resize(face, (200, 200))

            label, confidence = recognizer.predict(face)

            if confidence < 70 and label in labels:
                student_id = str(labels[label])
                color = (0, 255, 0)
                name = "ID: " + student_id

                if student_id not in recognized_today:
                    if mark_attendance(student_id):
                        recognized_today.add(student_id)
                        print("SUCCESS: Attendance recorded!")
                    else:
                        recognized_today.add(student_id)
                        print("Already marked today:", student_id)

            else:
                color = (0, 0, 255)
                name = "Unknown Face"

            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(
                frame, name, (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2
            )

        cv2.imshow("AI Face Recognition Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


import numpy as np

if __name__ == "__main__":
    recognize_faces()
