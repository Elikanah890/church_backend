from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class PersonCreate(BaseModel):
    unique_face_id: str
    gender: Optional[str] = "unknown"

class PersonResponse(BaseModel):
    id: int
    unique_face_id: str
    gender: str
    first_seen: datetime
    last_seen: datetime

    model_config = ConfigDict(from_attributes=True)
