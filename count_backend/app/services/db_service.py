# app/services/db_service.py
import os
from datetime import datetime
import numpy as np  # needed for converting embeddings
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models import session as session_model, person as person_model, image as image_model, analytics as analytics_model

# -----------------------------
# DATABASE SERVICE
# -----------------------------
class DBService:
    def __init__(self, db: Session):
        self.db = db

    # -----------------------------
    # SESSION MANAGEMENT
    # -----------------------------
    def create_session(self, name: str = "church_service", create_analytics: bool = True):
        """Create a new session for a video stream"""
        db_session = session_model.Session(
            session_name=name,
            start_time=datetime.now()
        )
        self.db.add(db_session)
        self.db.commit()
        self.db.refresh(db_session)

        if create_analytics:
            analytics = analytics_model.Analytics(
                session_id=db_session.id,
                male_count=0,
                female_count=0,
                boy_child_count=0,
                girl_child_count=0,
                unknown_count=0,
                total_count=0,
                created_at=datetime.now()
            )
            self.db.add(analytics)
            self.db.commit()
        return db_session.id

    def get_all_sessions(self):
        """Return all sessions"""
        return self.db.query(session_model.Session).all()

    # -----------------------------
    # LEGACY BACKFILL
    # -----------------------------
    def backfill_legacy_persons(self):
        legacy_session_id = self.create_session("legacy_session", create_analytics=False)

        old_persons = self.db.query(person_model.Person).filter(person_model.Person.session_id.is_(None)).all()
        for person in old_persons:
            person.session_id = legacy_session_id
        self.db.commit()

        counts = {
            "male": 0,
            "female": 0,
            "boy child": 0,
            "girl child": 0,
            "unknown": 0
        }

        for person in old_persons:
            gender = person.gender if person.gender in counts else "unknown"
            counts[gender] += 1

        total_count = sum(counts.values())

        if total_count > 0:
            self.db.execute(
                text("""
                    INSERT INTO analytics
                    (session_id, male_count, female_count, boy_child_count, girl_child_count, unknown_count, total_count, created_at)
                    VALUES
                    (:session_id, :male_count, :female_count, :boy_child_count, :girl_child_count, :unknown_count, :total_count, :created_at)
                """),
                {
                    "session_id": legacy_session_id,
                    "male_count": counts["male"],
                    "female_count": counts["female"],
                    "boy_child_count": counts["boy child"],
                    "girl_child_count": counts["girl child"],
                    "unknown_count": counts["unknown"],
                    "total_count": total_count,
                    "created_at": datetime.now()
                }
            )
            self.db.commit()

        return legacy_session_id

    # -----------------------------
    # PERSON MANAGEMENT
    # -----------------------------
    def add_person(self, unique_face_id: str, embedding, gender: str = "unknown", age: int = None, session_id: int = None):
        if embedding is not None:
            if isinstance(embedding, list):
                embedding = np.array(embedding, dtype=np.float32).tobytes()
            elif isinstance(embedding, np.ndarray):
                embedding = embedding.astype(np.float32).tobytes()

        new_person = person_model.Person(
            unique_face_id=unique_face_id,
            embedding=embedding,
            gender=gender,
            age=age,
            session_id=session_id
        )
        self.db.add(new_person)
        self.db.commit()
        self.db.refresh(new_person)

        if session_id is not None:
            self.update_analytics(session_id=session_id, gender=gender, age=age)

        return new_person

    def update_person_gender(self, person_id: int, gender: str, age: int = None, session_id: int = None):
        person = self.db.query(person_model.Person).filter(person_model.Person.id == person_id).first()
        if not person:
            return None

        if session_id is not None and person.gender != gender:
            if person.gender == "male":
                self._adjust_analytics(session_id, "male", decrement=True)
            elif person.gender == "female":
                self._adjust_analytics(session_id, "female", decrement=True)
            elif person.gender == "boy child":
                self._adjust_analytics(session_id, "boy child", decrement=True)
            elif person.gender == "girl child":
                self._adjust_analytics(session_id, "girl child", decrement=True)
            else:
                self._adjust_analytics(session_id, "unknown", decrement=True)

            self.update_analytics(session_id=session_id, gender=gender)

        person.gender = gender
        if age is not None:
            person.age = age

        self.db.commit()
        return person

    def get_all_persons(self):
        persons = self.db.query(person_model.Person).all()
        for person in persons:
            if person.embedding:
                if isinstance(person.embedding, bytes):
                    person.embedding = np.frombuffer(person.embedding, dtype=np.float32)
                else:
                    person.embedding = np.array(person.embedding, dtype=np.float32)
        return persons

    def get_persons_by_session(self, session_id: int):
        persons = self.db.query(person_model.Person).filter(person_model.Person.session_id == session_id).all()
        output = []
        for p in persons:
            emb_val = None
            try:
                if p.embedding:
                    if isinstance(p.embedding, bytes):
                        emb_arr = np.frombuffer(p.embedding, dtype=np.float32)
                    else:
                        emb_arr = np.array(p.embedding, dtype=np.float32)
                    emb_val = emb_arr.tolist()
            except Exception:
                emb_val = None

            output.append({
                "id": p.id,
                "unique_face_id": p.unique_face_id,
                "gender": p.gender,
                "age": p.age,
                "first_seen": p.first_seen.isoformat() if p.first_seen else None,
                "last_seen": p.last_seen.isoformat() if p.last_seen else None,
                "session_id": p.session_id,
                "embedding": emb_val
            })
        return output

    def get_person_by_id(self, person_id: int):
        person = self.db.query(person_model.Person).filter(person_model.Person.id == person_id).first()
        if person and person.embedding:
            if isinstance(person.embedding, bytes):
                try:
                    person.embedding = np.frombuffer(person.embedding, dtype=np.float32)
                except Exception:
                    pass
            else:
                try:
                    person.embedding = np.array(person.embedding, dtype=np.float32)
                except Exception:
                    pass
        return person

    def get_person_by_face_id(self, unique_face_id: str):
        person = self.db.query(person_model.Person).filter(person_model.Person.unique_face_id == unique_face_id).first()
        if person and person.embedding:
            if isinstance(person.embedding, bytes):
                try:
                    person.embedding = np.frombuffer(person.embedding, dtype=np.float32)
                except Exception:
                    pass
            else:
                try:
                    person.embedding = np.array(person.embedding, dtype=np.float32)
                except Exception:
                    pass
        return person

    # -----------------------------
    # IMAGE MANAGEMENT (OPTION C)
    # -----------------------------
    def add_image_new(self, person_id: int, image_bytes: bytes, session_id: int = None, unique_face_id: str = None, gender: str = "unknown", age: int = None):
        # Check if person exists
        person = self.db.query(person_model.Person).filter(person_model.Person.id == person_id).first()
        if not person:
            if unique_face_id is None:
                unique_face_id = f"unknown_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            person = self.add_person(
                unique_face_id=unique_face_id,
                embedding=None,
                gender=gender,
                age=age,
                session_id=session_id
            )
            person_id = person.id

        images_dir = "saved_images_new"
        os.makedirs(images_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S%f")
        filename = f"{person_id}_{timestamp}.jpg"
        file_path = os.path.join(images_dir, filename)

        with open(file_path, "wb") as f:
            f.write(image_bytes)

        new_image = image_model.ImageNew(
            person_id=person_id,
            image_path=file_path
        )
        self.db.add(new_image)
        self.db.commit()
        self.db.refresh(new_image)
        return new_image

    # -----------------------------
    # ANALYTICS MANAGEMENT
    # -----------------------------
    def update_analytics(self, session_id: int, gender: str, age: int = None):
        analytics = self.db.query(analytics_model.Analytics).filter(
            analytics_model.Analytics.session_id == session_id
        ).first()

        if not analytics:
            return

        if gender == "male":
            analytics.male_count += 1
        elif gender == "female":
            analytics.female_count += 1
        elif gender == "boy child":
            analytics.boy_child_count += 1
        elif gender == "girl child":
            analytics.girl_child_count += 1
        else:
            analytics.unknown_count += 1

        analytics.total_count += 1
        self.db.commit()

    def _adjust_analytics(self, session_id: int, gender: str, decrement: bool = False):
        analytics = self.db.query(analytics_model.Analytics).filter(
            analytics_model.Analytics.session_id == session_id
        ).first()

        if not analytics:
            return

        delta = -1 if decrement else 1

        if gender == "male":
            analytics.male_count += delta
        elif gender == "female":
            analytics.female_count += delta
        elif gender == "boy child":
            analytics.boy_child_count += delta
        elif gender == "girl child":
            analytics.girl_child_count += delta
        else:
            analytics.unknown_count += delta

        analytics.total_count += delta
        self.db.commit()

    # -----------------------------
    # SESSION SUMMARY
    # -----------------------------
    def get_session_summary(self, session_id: int):
        analytics = self.db.query(analytics_model.Analytics).filter(
            analytics_model.Analytics.session_id == session_id
        ).first()
        if analytics:
            return {
                "male_count": analytics.male_count,
                "female_count": analytics.female_count,
                "boy_child_count": analytics.boy_child_count,
                "girl_child_count": analytics.girl_child_count,
                "unknown_count": analytics.unknown_count,
                "total_count": analytics.total_count
            }
        return {}

    def get_all_analytics(self):
        analytics_list = self.db.query(analytics_model.Analytics).all()
        output = []
        for a in analytics_list:
            output.append({
                "id": a.id,
                "session_id": a.session_id,
                "male_count": a.male_count,
                "female_count": a.female_count,
                "boy_child_count": a.boy_child_count,
                "girl_child_count": a.girl_child_count,
                "unknown_count": a.unknown_count,
                "total_count": a.total_count,
                "created_at": a.created_at.isoformat() if a.created_at else None
            })
        return output

    # -----------------------------
    # 🔹 NEW METHOD: API-friendly persons (no embeddings)
    # -----------------------------
    def get_all_persons_for_api(self):
        """Return all persons without embeddings for API / frontend"""
        persons = self.get_all_persons()
        output = []
        for p in persons:
            output.append({
                "id": p.id,
                "unique_face_id": p.unique_face_id,
                "gender": p.gender,
                "age": p.age,
                "first_seen": p.first_seen.isoformat() if p.first_seen else None,
                "last_seen": p.last_seen.isoformat() if p.last_seen else None,
                "session_id": p.session_id
            })
        return output
