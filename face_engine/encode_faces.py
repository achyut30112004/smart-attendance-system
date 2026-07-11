import os
import pickle
from deepface import DeepFace

KNOWN_FACES_DIR = "known_faces"

known_embeddings = {}

for file_name in os.listdir(KNOWN_FACES_DIR):

    file_path = os.path.join(
        KNOWN_FACES_DIR,
        file_name
    )

    person_name = os.path.splitext(
        file_name
    )[0]

    try:

        embedding = DeepFace.represent(
            img_path=file_path,
            model_name="Facenet",
            enforce_detection=False
        )

        known_embeddings[person_name] = embedding[0]["embedding"]

        print(f"{person_name} encoded successfully")

    except Exception as e:
        print(e)

# Save embeddings
with open(
    "face_embeddings.pkl",
    "wb"
) as file:

    pickle.dump(
        known_embeddings,
        file
    )

print("All face embeddings saved")