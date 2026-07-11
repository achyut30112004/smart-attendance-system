from flask import Blueprint, render_template

from models.attendance_model import Attendance

attendance_bp = Blueprint(
    "attendance_bp",
    __name__
)

@attendance_bp.route("/attendance")

def attendance_page():

    attendance_records = Attendance.query.all()

    total_records = len(attendance_records)

    present_count = 0

    absent_count = 0

    for record in attendance_records:

        if record.status == "Present":

            present_count += 1

        else:

            absent_count += 1

    return render_template(
        "attendance.html",
        records=attendance_records,
        total_records=total_records,
        present_count=present_count,
        absent_count=absent_count
    )