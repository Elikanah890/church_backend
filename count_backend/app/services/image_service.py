import os
import cv2
from datetime import datetime

class ImageService:
    def __init__(self, base_path='stored_images'):
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)

    def save_face_image(self, unique_id: str, face_img) -> str:
        """
        Save cropped face image with unique filename
        """
        filename = f"{unique_id}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}.jpg"
        path = os.path.join(self.base_path, filename)
        cv2.imwrite(path, face_img)
        return path
