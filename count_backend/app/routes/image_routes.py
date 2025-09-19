from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from app.services.db_service import DBService

router = APIRouter(prefix="/images", tags=["Images"])

def get_db_service():
    config = {
        "host": "localhost",
        "user": "root",
        "password": "Elkanahbaha%402007",
        "database": "count_db"
    }
    return DBService(config)

@router.post("/")
def upload_image(person_id: str, file: UploadFile = File(...), db_service: DBService = Depends(get_db_service)):
    """
    Upload an image for a person and save it in the database.
    """
    try:
        image_bytes = file.file.read()
        path = db_service.save_person_image(person_id, image_bytes)
        return {"image_path": path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
