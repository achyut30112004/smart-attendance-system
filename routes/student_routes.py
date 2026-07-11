import os
import pickle

from flask import (
    Blueprint,
    render_template,
    request
)

from deepface import DeepFace

from models.student_model import Student

from database import db

student_bp = Blueprint(
    "student_bp",
    __name__
)

# Home Page

@student_bp.route("/")

def home():

    return render_template("index.html")

# Add Student

@student_bp.route(
    "/add_student",
    methods=["POST"]
)

def add_student():

    name = request.form["name"]

    student_id = request.form["student_id"]

    department = request.form["department"]

    image = request.files["image"]

    # Save image path
    image_path = (
        f"uploads/student_faces/{name}.jpg"
    )

    image.save(image_path)

    # Save student in database
    new_student = Student(

        name=name,

        student_id=student_id,

        department=department
    )

    db.session.add(new_student)

    db.session.commit()

    # Generate embedding
    embedding = DeepFace.represent(

        img_path=image_path,

        model_name="Facenet",

        enforce_detection=False
    )

    current_embedding = embedding[0]["embedding"]

    # Load existing embeddings
    embeddings_path = "face_embeddings.pkl"

    if os.path.exists(embeddings_path):

        with open(
            embeddings_path,
            "rb"
        ) as file:

            embeddings = pickle.load(file)

    else:

        embeddings = {}

    # Add new embedding
    embeddings[name] = current_embedding

    # Save updated embeddings
    with open(
        embeddings_path,
        "wb"
    ) as file:

        pickle.dump(
            embeddings,
            file
        )

    return f"""

    <h2>
        Student Registered Successfully
    </h2>

    <a href="/">
        Register Another Student
    </a>

    """