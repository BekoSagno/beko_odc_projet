from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import face_recognition
import numpy as np
import cv2
import os
from typing import List

app = FastAPI(title="Face Recognition API")

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Mets ton domaine en prod si besoin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Chargement des visages connus ---
KNOWN_FACES_DIR = "known_faces"
known_encodings: List[np.ndarray] = []
known_names: List[str] = []

print("🔄 Chargement des visages connus...")
for person_name in os.listdir(KNOWN_FACES_DIR):
    person_dir = os.path.join(KNOWN_FACES_DIR, person_name)
    if not os.path.isdir(person_dir):
        continue
    for filename in os.listdir(person_dir):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            img_path = os.path.join(person_dir, filename)
            image = face_recognition.load_image_file(img_path)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                known_encodings.append(encodings[0])
                known_names.append(person_name)
print(f"✅ {len(known_names)} visages connus chargés.")


@app.get("/")
def root():
    return {"message": "Bienvenue sur l'API de reconnaissance faciale !"}


@app.post("/recognize")
async def recognize(file: UploadFile = File(...)):
    """
    Reçoit une image et renvoie :
      - nom du visage
      - coordonnées de la boîte
      - couleur ("green" si reconnu, "red" sinon)
    """
    try:
        image_data = await file.read()
        np_arr = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        results = []
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            name = "Inconnu"
            color = "red"  # par défaut : rouge
            if True in matches:
                name = known_names[matches.index(True)]
                color = "green"  # reconnu => vert

            results.append({
                "name": name,
                "color": color,
                "box": {"top": top, "right": right, "bottom": bottom, "left": left}
            })

        return JSONResponse({"faces": results})

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
