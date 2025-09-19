import os
from datetime import datetime

def generate_image_filename(unique_face_id: str) -> str:
    """
    Generates a unique image filename based on the face ID and timestamp.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{unique_face_id}_{timestamp}.jpg"
    return filename

def ensure_directory(path: str):
    """
    Ensures that a directory exists; if not, creates it.
    """
    if not os.path.exists(path):
        os.makedirs(path)
