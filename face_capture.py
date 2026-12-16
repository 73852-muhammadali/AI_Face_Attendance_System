
import cv2
import os
import sys
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def capture_face():

    if len(sys.argv) < 2:
        print("Error: Student ID not provided!")
        return

    student_id = sys.argv[1].strip()

    if not student_id:
        print("Invalid Student ID!")
        return

    save_path = os.path.join(
        BASE_DIR,
        "dataset",
        "student_images",
        student_id
    )

    os.makedirs(save_path, exist_ok=True)

    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Unable to access webcam!")
        return

    count = len([
        f for f in os.listdir(save_path)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    print("Webcam started!")
    print("Press S to save image.")
    print("Press Q to finish capture.")

    while True:

        ret, frame = camera.read()

        if not ret:
            print("Unable to read camera.")
            break

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        faces = face_detector.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in faces:

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

        cv2.putText(
            frame,
            f"Images Saved: {count}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "AI Face Capture - Press S to Save, Q to Quit",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == ord("s") and len(faces) > 0:

            x, y, w, h = max(
                faces,
                key=lambda face: face[2] * face[3]
            )

            face_image = frame[y:y+h, x:x+w]

            count += 1

            filename = os.path.join(
                save_path,
                f"{student_id}_{count}.jpg"
            )

            cv2.imwrite(filename, face_image)

            print("Face image saved:", filename)

        elif key == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    print("Face capture completed!")

    if count > 0:

        print("Starting automatic face training...")

        train_file = os.path.join(
            BASE_DIR,
            "face_train.py"
        )

        subprocess.run(
            [sys.executable, train_file],
            cwd=BASE_DIR
        )


if __name__ == "__main__":
    capture_face()
