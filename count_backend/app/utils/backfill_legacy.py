# app/utils/backfill_legacy.py

from app.services.db_service import DBService
from app.models import person as person_model
from sqlalchemy.orm import Session
from datetime import datetime

def backfill_legacy_data(db: Session):
    db_service = DBService(db)

    # -------------------------
    # Step 1: Check or create legacy session
    # -------------------------
    legacy_session = db.query(db_service.db.query(db_service.db.query(person_model.Person).session_id).first().__class__).filter_by(session_name="legacy_session").first()
    
    if not legacy_session:
        # Create legacy session
        legacy_session_id = db_service.create_session(name="legacy_session")
    else:
        legacy_session_id = legacy_session.id

    print(f"[INFO] Using legacy session_id = {legacy_session_id}")

    # -------------------------
    # Step 2: Update old persons without session_id
    # -------------------------
    old_persons = db.query(person_model.Person).filter(person_model.Person.session_id.is_(None)).all()
    for person in old_persons:
        person.session_id = legacy_session_id
    db.commit()
    print(f"[INFO] Assigned {len(old_persons)} old persons to legacy session")

    # -------------------------
    # Step 3: Update analytics counts
    # -------------------------
    counts = {
        "male": 0,
        "female": 0,
        "boy child": 0,
        "girl child": 0,
        "unknown": 0
    }

    for person in old_persons:
        gender = person.gender
        if gender not in counts:
            gender = "unknown"
        counts[gender] += 1

    total_count = sum(counts.values())

    # Insert into analytics
    db.execute(
        f"""
        INSERT INTO analytics
        (session_id, male_count, female_count, boy_child_count, girl_child_count, unknown_count, total_count, created_at)
        VALUES
        (:session_id, :male_count, :female_count, :boy_child_count, :girl_child_count, :unknown_count, :total_count, :created_at)
        """,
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
    db.commit()
    print(f"[INFO] Analytics updated for legacy session")
