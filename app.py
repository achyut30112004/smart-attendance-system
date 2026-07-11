from flask import Flask, render_template, redirect, request
import sqlite3
import cv2
import os
import face_recognition
import numpy as np
from datetime import datetime
from collections import Counter

app = Flask(__name__)

# ==========================================
# DATABASE SETUP
# ==========================================

def init_db():

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()

    # ATTENDANCE TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        time TEXT,
        status TEXT

    )
    """)

    # STUDENTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        image TEXT

    )
    """)

    conn.commit()

    conn.close()


# ==========================================
# LOAD STUDENT FACES
# ==========================================

known_face_encodings = []

known_face_names = []

FACES_FOLDER = "students_faces"

print("Loading Student Faces...")

if not os.path.exists(FACES_FOLDER):

    os.makedirs(FACES_FOLDER)

for file in os.listdir(FACES_FOLDER):

    if file.endswith((".jpg", ".jpeg", ".png")):

        image_path = os.path.join(
            FACES_FOLDER,
            file
        )

        image = face_recognition.load_image_file(
            image_path
        )

        face_locations = (
            face_recognition.face_locations(image)
        )

        if len(face_locations) > 0:

            encoding = (
                face_recognition.face_encodings(image)[0]
            )

            known_face_encodings.append(
                encoding
            )

            name = os.path.splitext(file)[0]

            known_face_names.append(name)

            print(f"Loaded: {name}")

        else:

            print(
                f"No face found in {file}"
            )

print("AI Face Recognition Ready")


# ==========================================
# SCAN ATTENDANCE
# ==========================================

def scan_attendance():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        print("Camera not working")

        return

    start_time = datetime.now()

    detected = False

    while True:

        success, frame = camera.read()

        if not success:
            break

        # Resize for faster processing
        small_frame = cv2.resize(
            frame,
            (0, 0),
            fx=0.25,
            fy=0.25
        )

        rgb_small_frame = cv2.cvtColor(
            small_frame,
            cv2.COLOR_BGR2RGB
        )

        face_locations = (
            face_recognition.face_locations(
                rgb_small_frame
            )
        )

        face_encodings = (
            face_recognition.face_encodings(
                rgb_small_frame,
                face_locations
            )
        )

        for face_encoding in face_encodings:

            matches = (
                face_recognition.compare_faces(
                    known_face_encodings,
                    face_encoding
                )
            )

            face_distances = (
                face_recognition.face_distance(
                    known_face_encodings,
                    face_encoding
                )
            )

            name = "Unknown"

            if len(face_distances) > 0:

                best_match_index = np.argmin(
                    face_distances
                )

                if matches[best_match_index]:

                    name = known_face_names[
                        best_match_index
                    ]

                    today = datetime.now().strftime(
                        "%Y-%m-%d"
                    )

                    current_time = datetime.now().strftime(
                        "%H:%M:%S"
                    )

                    conn = sqlite3.connect(
                        "attendance.db"
                    )

                    cursor = conn.cursor()

                    # PREVENT DUPLICATE ATTENDANCE
                    cursor.execute("""
                    SELECT * FROM attendance
                    WHERE name=? AND date=?
                    """, (name, today))

                    existing = cursor.fetchone()

                    if existing is None:

                        cursor.execute("""
                        INSERT INTO attendance(
                            name,
                            date,
                            time,
                            status
                        )
                        VALUES (?, ?, ?, ?)
                        """, (
                            name,
                            today,
                            current_time,
                            "Present"
                        ))

                        conn.commit()

                        print(
                            f"{name} attendance marked"
                        )

                    else:

                        print(
                            f"{name} already marked today"
                        )

                    conn.close()

                    detected = True

                    break

        # AUTO CLOSE AFTER DETECTION
        if detected:
            break

        # AUTO CLOSE AFTER 7 SECONDS
        elapsed = (
            datetime.now() - start_time
        ).seconds

        if elapsed >= 7:

            print("Scan timeout")

            break

    camera.release()

    cv2.destroyAllWindows()


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():

    return redirect("/attendance")


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/attendance")
def attendance():

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()

    # TODAY DATE
    today = datetime.now().strftime("%Y-%m-%d")

    # TODAY'S RECORDS ONLY
    cursor.execute("""
    SELECT name, date, time, status
    FROM attendance
    WHERE date=?
    ORDER BY id DESC
    """, (today,))

    records = cursor.fetchall()

    # TOTAL ATTENDANCE TODAY
    total_attendance = len(records)

    # PRESENT STUDENTS TODAY
    cursor.execute("""
    SELECT COUNT(DISTINCT name)
    FROM attendance
    WHERE date=?
    """, (today,))

    present_students = cursor.fetchone()[0]

    # TOTAL REGISTERED STUDENTS
    cursor.execute("""
    SELECT COUNT(*)
    FROM students
    """)

    total_students = cursor.fetchone()[0]

    # ABSENT STUDENTS
    absent_students = (
        total_students - present_students
    )

    # TOP ACTIVE STUDENTS
    names = [record[0] for record in records]

    student_counts = Counter(names)

    top_students = student_counts.most_common(5)

    conn.close()

    return render_template(
        "attendance.html",
        records=records,
        total_attendance=total_attendance,
        present_students=present_students,
        absent_students=absent_students,
        total_students=total_students,
        top_students=top_students
    )


# ==========================================
# START SCAN
# ==========================================

@app.route("/start_scan", methods=["POST"])
def start_scan():

    scan_attendance()

    return redirect("/attendance")


# ==========================================
# ADD STUDENT
# ==========================================

@app.route("/add_student", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]

        photo = request.files["photo"]

        filename = f"{name}.jpg"

        save_path = os.path.join(
            "students_faces",
            filename
        )

        photo.save(save_path)

        # SAVE TO DATABASE
        conn = sqlite3.connect(
            "attendance.db"
        )

        cursor = conn.cursor()

        cursor.execute("""
        INSERT OR IGNORE INTO students(
            name,
            image
        )
        VALUES (?, ?)
        """, (name, filename))

        conn.commit()

        conn.close()

        # LOAD FACE INSTANTLY
        image = face_recognition.load_image_file(
            save_path
        )

        face_locations = (
            face_recognition.face_locations(image)
        )

        if len(face_locations) > 0:

            encoding = (
                face_recognition.face_encodings(image)[0]
            )

            known_face_encodings.append(
                encoding
            )

            known_face_names.append(
                name
            )

            print(
                f"{name} added successfully"
            )

        return redirect("/attendance")

    return render_template(
        "add_student.html"
    )


# ==========================================
# RUN APP
# ==========================================

if __name__ == "__main__":

    init_db()

    app.run(debug=True)