import cv2
from datetime import datetime
import csv
import os

# =========================================
# FACE DETECTOR
# =========================================

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

# =========================================
# CAMERA
# =========================================

camera = cv2.VideoCapture(0)

if not camera.isOpened():

    print("Camera Not Opening")
    exit()

print("Camera Started")

# =========================================
# ATTENDANCE FILE
# =========================================

attendance_file = "attendance.csv"

if not os.path.exists(attendance_file):

    with open(attendance_file, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Student Name",
            "Date",
            "Time",
            "Status"
        ])

# =========================================
# START TIME
# =========================================

start_time = datetime.now()

attendance_marked = False

# =========================================
# LOOP
# =========================================

while True:

    ret, frame = camera.read()

    if not ret:
        break

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60)
    )

    for (x, y, w, h) in faces:

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (0, 255, 0),
            2
        )

        # =====================================
        # MARK ATTENDANCE
        # =====================================

        if not attendance_marked:

            now = datetime.now()

            date = now.strftime("%Y-%m-%d")

            time = now.strftime("%H:%M:%S")

            with open(attendance_file, "a", newline="") as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Student",
                    date,
                    time,
                    "Present"
                ])

            print("Attendance Marked")

            attendance_marked = True

    # SHOW CAMERA
    cv2.imshow(
        "Smart Attendance System",
        frame
    )

    # AUTO CLOSE AFTER DETECTION
    if attendance_marked:

        cv2.waitKey(2000)
        break

    # AUTO CLOSE AFTER 15 SEC
    elapsed = (
        datetime.now() - start_time
    ).seconds

    if elapsed > 15:

        print("No Face Detected")
        break

    # PRESS Q TO CLOSE
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# =========================================
# CLEANUP
# =========================================

camera.release()

cv2.destroyAllWindows()

print("Camera Closed")