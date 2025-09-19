from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
import cv2
from app.services.db_service import DBService
from app.services.ml_service import MLService

router = APIRouter(prefix="/video", tags=["Video"])

# ------------------------------
# Dependency Injection
# ------------------------------
def get_db_service():
    config = {
        "host": "localhost",
        "user": "root",
        "password": "Elkanahbaha@2007",  # Your MySQL root password
        "database": "count_db"
    }
    return DBService(config)

def get_ml_service(db_service: DBService = Depends(get_db_service)):
    return MLService(db_service)

# ------------------------------
# Video Stream Generator
# ------------------------------
def gen_frames(ip_camera_url: str, ml_service: MLService, session_id: int):
    cap = cv2.VideoCapture(ip_camera_url)
    if not cap.isOpened():
        raise RuntimeError("Cannot open IP webcam stream. Check URL or WiFi connection.")

    while True:
        success, frame = cap.read()
        if not success or frame is None:
            continue

        # Process frame and update DB/analytics
        results = ml_service.process_frame(frame, session_id)

        # Draw bounding boxes and gender labels
        for r in results:
            x, y, w, h = r.get("bbox", (0, 0, 0, 0))
            gender = r.get("gender", "unknown")
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, gender, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# ------------------------------
# Video Feed Endpoint
# ------------------------------
@router.get("/feed")
def video_feed(
    ml_service: MLService = Depends(get_ml_service),
    ip_camera_url: str = "http://172.16.173.200:8080/video"
):
    """
    Streams live video from IP webcam with face detection, gender classification,
    and automatic DB updates.
    """
    # Create a single persistent session for this stream
    session_id = ml_service.db.create_session("live_stream_session")

    return StreamingResponse(gen_frames(ip_camera_url, ml_service, session_id),
                             media_type="multipart/x-mixed-replace; boundary=frame")
