from models.attendance_model import Attendance
from database import db

from datetime import datetime

def mark_attendance(student_name):

    current_date = datetime.now().strftime("%Y-%m-%d")

    current_time = datetime.now().strftime("%H:%M:%S")

    # CHECK IF ALREADY MARKED TODAY

    existing_attendance = Attendance.query.filter_by(
        student_name=student_name,
        date=current_date
    ).first()

    if existing_attendance:

        return "Already Marked"

    # SAVE NEW ATTENDANCE

    new_attendance = Attendance(

        student_name=student_name,

        date=current_date,

        time=current_time,

        status="Present"
    )

    db.session.add(new_attendance)

    db.session.commit()

    return "Attendance Marked"