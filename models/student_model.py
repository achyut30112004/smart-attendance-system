from database import db

class Student(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    image_path = db.Column(
        db.String(300),
        nullable=False
    )