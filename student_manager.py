
import os
import numpy as np

from database import connect_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def delete_student_data(student_id):

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = ?",
            (student_id,)
        )

        student = cursor.fetchone()

        if student is None:
            return False

        # Delete student attendance and registration
        cursor.execute(
            "DELETE FROM attendance WHERE student_id = ?",
            (student_id,)
        )

        cursor.execute(
            "DELETE FROM students WHERE student_id = ?",
            (student_id,)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    # Delete student's captured face images
    image_folder = os.path.join(
        BASE_DIR,
        "dataset",
        "student_images",
        student_id
    )

    if os.path.exists(image_folder):

        import shutil
        shutil.rmtree(image_folder)

    # Retrain model for remaining students
    train_file = os.path.join(BASE_DIR, "face_train.py")

    if os.path.exists(train_file):
        import subprocess
        import sys

        subprocess.run(
            [sys.executable, train_file],
            cwd=BASE_DIR,
            check=True
        )

    return True
