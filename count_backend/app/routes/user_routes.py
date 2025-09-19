from fastapi import APIRouter, HTTPException, Depends
from app.services.db_service import DBService

router = APIRouter(prefix="/users", tags=["Users"])

# Dependency to get DBService
def get_db_service():
    config = {
        "host": "localhost",
        "user": "root",
        "password": "Elkanahbaha%402007",
        "database": "count_db"
    }
    return DBService(config)

@router.post("/")
def add_person(unique_face_id: str, db_service: DBService = Depends(get_db_service)):
    """
    Create a new person with unique_face_id.
    """
    existing_gender = db_service.get_person_gender(unique_face_id)
    if existing_gender:
        raise HTTPException(status_code=400, detail="Person already exists")
    db_service.check_or_create_person(None, None)  # You can modify to pass proper image/embedding
    return {"message": f"Person {unique_face_id} created successfully."}

@router.get("/")
def get_all_persons(db_service: DBService = Depends(get_db_service)):
    """
    Get all persons from DB.
    """
    # You can add a method in DBService to list all persons
    return {"message": "List of all persons will be returned here."}
