# app/main.py
# ------------------------------
# FORCE CPU ONLY (disable GPU / CUDA)
# ------------------------------
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"  # Ensure TensorFlow / DeepFace use CPU only

# ------------------------------
# IMPORTS
# ------------------------------
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
import cv2
import numpy as np
import time

from app.services.db_service import DBService
from app.services.ml_service import MLService
from app.services.db_session import get_db_session, get_db
from app.models import person as person_model
from app.schemas import PersonSchema, AnalyticsSchema
from app.routes.data_routes import router as data_router  # ✅ Router import

# ------------------------------
# FASTAPI APP
# ------------------------------
app = FastAPI(title="Count Backend API", version="0.1.0")

# ------------------------------
# CORS
# ------------------------------
origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------
# LIVE SESSION
# ------------------------------
live_session_id = None
legacy_session_id = None  # For old persons_new backfill

# ------------------------------
# LEGACY BACKFILL FUNCTION
# ------------------------------
def backfill_legacy_data():
    global legacy_session_id
    with get_db_session() as db:
        db_service = DBService(db)
        legacy_session_id = db_service.backfill_legacy_persons()
        print(f"[INFO] Legacy session created with ID: {legacy_session_id}")

# ------------------------------
# BACKFILL OLD DATA ON START
# ------------------------------
backfill_legacy_data()

# ------------------------------
# IP WEBCAM
# ------------------------------
ip_camera_url = "http://192.168.2.100:8080/video"  # Update if phone IP changes

# ------------------------------
# VIDEO STREAM GENERATOR
# ------------------------------
def gen_frames():
    global live_session_id

    while True:
        cap = cv2.VideoCapture(ip_camera_url)
        if not cap.isOpened():
            placeholder = np.zeros((360, 640, 3), dtype=np.uint8)
            cv2.putText(placeholder, "No camera connection", (20, 180),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            ret, buffer = cv2.imencode('.jpg', placeholder)
            if not ret:
                time.sleep(1)
                continue
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            time.sleep(1)
            continue

        # Create live session if not yet started
        if live_session_id is None:
            with get_db_session() as db:
                db_service = DBService(db)
                live_session_id = db_service.create_session("live_session")

        while True:
            success, frame = cap.read()
            if not success or frame is None:
                cap.release()
                break

            with get_db_session() as db:
                db_service = DBService(db)
                ml_service = MLService(db_service)

                results = ml_service.process_frame(frame, live_session_id)

                for r in results:
                    x, y, w, h = r.get("bbox", (0, 0, 0, 0))
                    gender_label = r.get("gender", "unknown")
                    age_label = r.get("age", "?")
                    display_text = f"{gender_label}, {age_label}"
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(frame, display_text, (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

# ------------------------------
# ROUTES
# ------------------------------
@app.get("/video_feed")
def video_feed():
    return StreamingResponse(gen_frames(),
                             media_type="multipart/x-mixed-replace; boundary=frame")


@app.post("/start_session")
def start_session():
    global live_session_id
    if live_session_id is None:
        with get_db_session() as db:
            db_service = DBService(db)
            live_session_id = db_service.create_session("live_session")
        return {"message": "Live session started", "session_id": live_session_id}
    else:
        return {"message": "Session already running", "session_id": live_session_id}


@app.post("/stop_session")
def stop_session():
    global live_session_id
    if live_session_id is not None:
        with get_db_session() as db:
            db_service = DBService(db)
            session_summary = db_service.get_session_summary(live_session_id)
        live_session_id = None
        return {"message": "Live session stopped", "summary": session_summary}
    else:
        return {"message": "No active session to stop"}


@app.get("/")
def root():
    return {"message": "Count Backend API running with live video & gender detection!"}


@app.head("/")
def root_head():
    return JSONResponse(content={"message": "Backend alive"})


# ------------------------------
# INCLUDE DATA ROUTER
# ------------------------------
app.include_router(data_router)
