# app/services/ml_service.py
import cv2
import numpy as np
import uuid
from deepface import DeepFace
from app.services import db_service
from threading import Lock


class MLService:
    def __init__(self, db_service_instance: db_service.DBService):
        self.db_service = db_service_instance
        # Cache existing persons in memory
        self._person_cache = []
        self._cache_lock = Lock()
        self.refresh_cache()

        # -------------------------
        # Load Haar cascade once
        # -------------------------
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    # -----------------------------
    # FACE UTILS
    # -----------------------------
    @staticmethod
    def generate_face_id() -> str:
        """Generate unique face ID"""
        return str(uuid.uuid4())

    @staticmethod
    def get_face_embedding(face_img):
        """Extract face embedding vector using DeepFace Facenet"""
        try:
            embedding = DeepFace.represent(
                face_img,
                model_name="Facenet",
                enforce_detection=False
            )[0]["embedding"]
            return np.array(embedding, dtype=np.float32).tolist()
        except Exception as e:
            print(f"[ERROR] Embedding failed: {e}")
            return None

    @staticmethod
    def classify_gender_age(face_img):
        """Classify gender + age using DeepFace"""
        try:
            preds = DeepFace.analyze(
                face_img,
                actions=["gender", "age"],
                enforce_detection=False,
                detector_backend="opencv"
            )
            gender = preds[0]["dominant_gender"]
            age = preds[0]["age"]

            # Normalize gender labels
            gender_lower = str(gender).lower()
            if gender_lower in ["man", "male"]:
                gender = "male"
            elif gender_lower in ["woman", "female"]:
                gender = "female"
            else:
                gender = "unknown"

            # Age-based child classification
            if age is not None and age < 18:
                if gender == "male":
                    gender_label = "boy child"
                elif gender == "female":
                    gender_label = "girl child"
                else:
                    gender_label = "unknown"
            else:
                gender_label = gender

            return gender_label, age
        except Exception as e:
            print(f"[ERROR] Gender/Age classification failed: {e}")
            return "unknown", None

    # -----------------------------
    # CACHE MANAGEMENT
    # -----------------------------
    def refresh_cache(self):
        """Load all persons from DB into memory cache"""
        try:
            with self._cache_lock:
                self._person_cache = self.db_service.get_all_persons()
        except Exception as e:
            print(f"[ERROR] Failed to refresh person cache: {e}")

    def add_to_cache(self, person):
        """Add new person to in-memory cache"""
        with self._cache_lock:
            self._person_cache.append(person)

    # -----------------------------
    # MAIN FACE PROCESSING
    # -----------------------------
    def process_frame(self, frame, session_id: int):
        """
        Detect faces, check duplicates using cache, store new persons,
        update analytics, and return bounding boxes + labels.
        ✅ Optimized for single commit per new person
        ✅ Returns real-time gender labeling: male/female/boy_child/girl_child
        """
        results = []

        # -------------------------
        # Resize frame for faster processing
        # -------------------------
        scale_factor = 0.5  # reduce size to 50%
        small_frame = cv2.resize(frame, (0, 0), fx=scale_factor, fy=scale_factor)
        gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)

        # Haar cascade detection (reuse loaded cascade)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

        # Adjust bounding boxes back to original frame size
        faces = [(int(x/scale_factor), int(y/scale_factor), int(w/scale_factor), int(h/scale_factor)) 
                 for (x, y, w, h) in faces]

        # Use cached persons to avoid DB calls every frame
        with self._cache_lock:
            existing_persons = list(self._person_cache)

        for (x, y, w, h) in faces:
            face_img = frame[y:y+h, x:x+w]  # use original frame for DeepFace

            # Get embedding
            embedding = self.get_face_embedding(face_img)
            if embedding is None:
                continue

            embedding_np = np.array(embedding, dtype=np.float32)

            # -------------------------
            # Check if this face already counted
            # -------------------------
            found_match = False
            matched_person = None

            for person in existing_persons:
                if person.embedding is not None:
                    stored = person.embedding
                    cos_sim = np.dot(embedding_np, stored) / (
                        np.linalg.norm(embedding_np) * np.linalg.norm(stored)
                    )
                    if cos_sim > 0.7:  # Threshold for same person
                        found_match = True
                        matched_person = person
                        break

            if not found_match:
                # New person → assign ID and classify
                face_id = self.generate_face_id()
                gender_label, age = self.classify_gender_age(face_img)

                # -------------------------
                # Save person in DB (single commit)
                # -------------------------
                new_person = self.db_service.add_person(
                    unique_face_id=face_id,
                    embedding=embedding,
                    gender=gender_label,
                    age=age,
                    session_id=session_id  # ensures person is linked to session
                )

                # Add to cache
                self.add_to_cache(new_person)

                # Save image snapshot into images_new ✅ UPDATED
                _, buffer = cv2.imencode(".jpg", face_img)
                self.db_service.add_image_new(new_person.id, buffer.tobytes(), session_id)

                # Update analytics (counts only new persons)
                self.db_service.update_analytics(session_id, gender_label, age)

                label_gender = gender_label
                label_age = age if age is not None else "?"
            else:
                # Already counted → just reuse info
                label_gender = matched_person.gender
                label_age = matched_person.age if matched_person.age is not None else "?"

            # Add results for drawing
            results.append({
                "person_id": matched_person.id if found_match else new_person.id,
                "bbox": (x, y, w, h),
                "gender": label_gender,
                "age": label_age
            })

        return results
