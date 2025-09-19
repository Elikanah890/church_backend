from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.services.db_service import DBService
from app.services.db_session import get_db
from app.models import person as person_model
from app.schemas import PersonSchema, AnalyticsSchema  # ✅ include AnalyticsSchema

router = APIRouter(prefix="/data")

# ------------------------------
# GET ALL PERSONS
# ------------------------------
@router.get("/persons", response_model=list[PersonSchema])
def get_all_persons(db: Session = Depends(get_db)):
    db_service = DBService(db)
    return db_service.get_all_persons_for_api()  # ✅ API-friendly version

# ------------------------------
# GET PERSON BY ID
# ------------------------------
@router.get("/persons/{person_id}", response_model=PersonSchema)
def get_person(person_id: int, db: Session = Depends(get_db)):
    db_service = DBService(db)
    return db_service.get_person_by_id(person_id)

# ------------------------------
# GET ALL ANALYTICS
# ------------------------------
@router.get("/analytics", response_model=list[AnalyticsSchema])
def get_all_analytics(db: Session = Depends(get_db)):
    db_service = DBService(db)
    return db_service.get_all_analytics()
