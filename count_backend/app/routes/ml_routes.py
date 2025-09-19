from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.services.db_service import DBService
from app.services.ml_service import MLService
import numpy as np
import cv2

router = APIRouter(prefix="/ml", tags=["ML"])

# ------------------------------
# Dependency Injection
# ------------------------------
def get_db_service():
    config = {
        "host": "localhost",
        "user": "root",
        "password": "Elkanahbaha@2007",  # ensure correct MySQL password
        "database": "count_db"
    }
    return DBService(config)

def get_ml_service(db_service: DBService = Depends(get_db_service)):
    return MLService(db_service)

# ------------------------------
# Helper Function
# ------------------------------
def read_image(file: UploadFile) -> np.ndarray:
    """Convert uploaded file to OpenCV image."""
    file_bytes = np.frombuffer(file.file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image file")
    return img

# ------------------------------
# Routes
# ------------------------------
@router.post("/gender")
def gender_classification(file: UploadFile = File(...), ml_service: MLService = Depends(get_ml_service)):
    """Detect faces and classify gender without saving to DB."""
    img = read_image(file)
    faces = ml_service.detect_faces(img)
    results = []
    for f in faces:
        face_crop = f["face_img"]
        gender = ml_service.classify_gender(face_crop)
        x, y, w, h = f["bbox"]
        results.append({"bbox": [int(x), int(y), int(w), int(h)], "gender": gender})
    return {"faces": results}

@router.post("/faces")
def face_detection(file: UploadFile = File(...), ml_service: MLService = Depends(get_ml_service)):
    """Detect faces only (no gender classification or DB update)."""
    img = read_image(file)
    faces = ml_service.detect_faces(img)
    results = [{"bbox": [int(x), int(y), int(w), int(h)]} for f in faces for (x, y, w, h) in [f["bbox"]]]
    return {"faces_detected": results}

@router.post("/process")
def process_and_save(
    file: UploadFile = File(...),
    session_id: int | None = None,
    ml_service: MLService = Depends(get_ml_service)
):
    """
    Process uploaded image:
    - Detect faces
    - Compute embeddings
    - Classify gender
    - Save images and update last_seen
    - Update analytics
    """
    img = read_image(file)

    # Create session if not provided
    if session_id is None:
        session_id = ml_service.db.create_session("upload_session")

    results = ml_service.process_frame(img, session_id)

    response = []
    for r in results:
        x, y, w, h = r["bbox"]
        response.append({
            "unique_id": r["unique_id"],
            "gender": r["gender"],
            "bbox": [int(x), int(y), int(w), int(h)]
        })

    return {"message": "Faces processed and saved.", "results": response}
