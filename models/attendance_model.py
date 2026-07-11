from database import db

class Attendance(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    student_name = db.Column(
        db.String(100)
    )

    date = db.Column(
        db.String(50)
    )

    time = db.Column(
        db.String(50)
    )

    status = db.Column(
        db.String(20)
    )