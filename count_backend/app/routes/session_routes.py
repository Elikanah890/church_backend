# app/routes/session_routes.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.services.db_service import DBService
from app.main import get_db_session

router = APIRouter(prefix="", tags=["Sessions"])


@router.get("/sessions")
def list_sessions():
    """Return list of sessions"""
    with get_db_session() as db:
        svc = DBService(db)
        sessions = svc.get_all_sessions()
        out = []
        for s in sessions:
            out.append({
                "id": s.id,
                "session_name": s.session_name,
                "start_time": s.start_time.isoformat() if s.start_time else None,
                "end_time": s.end_time.isoformat() if s.end_time else None
            })
        return JSONResponse(out)


@router.get("/sessions/{session_id}/summary")
def session_summary(session_id: int):
    """Return analytics summary for a session"""
    with get_db_session() as db:
        svc = DBService(db)
        summary = svc.get_session_summary(session_id)
        if not summary:
            raise HTTPException(status_code=404, detail="Session analytics not found")
        return JSONResponse(summary)


@router.get("/sessions/{session_id}/persons")
def session_persons(session_id: int):
    """Return persons assigned to a session"""
    with get_db_session() as db:
        svc = DBService(db)
        persons = svc.get_persons_by_session(session_id)
        return JSONResponse(persons)


@router.get("/persons")
def all_persons():
    """Return all persons (excluding embeddings or including if you want)"""
    with get_db_session() as db:
        svc = DBService(db)
        persons = svc.get_all_persons()
        # Convert SQLAlchemy objects to serializable dicts (omit huge embedding bytes)
        out = []
        for p in persons:
            out.append({
                "id": p.id,
                "unique_face_id": p.unique_face_id,
                "gender": p.gender,
                "age": p.age,
                "first_seen": p.first_seen.isoformat() if p.first_seen else None,
                "last_seen": p.last_seen.isoformat() if p.last_seen else None,
                "session_id": getattr(p, "session_id", None)
            })
        return JSONResponse(out)


@router.get("/persons/{person_id}")
def person_detail(person_id: int):
    """Return single person detail"""
    with get_db_session() as db:
        svc = DBService(db)
        person = svc.get_person_by_id(person_id)
        if not person:
            raise HTTPException(status_code=404, detail="Person not found")
        return JSONResponse({
            "id": person.id,
            "unique_face_id": person.unique_face_id,
            "gender": person.gender,
            "age": person.age,
            "first_seen": person.first_seen.isoformat() if person.first_seen else None,
            "last_seen": person.last_seen.isoformat() if person.last_seen else None,
            "session_id": getattr(person, "session_id", None)
        })
