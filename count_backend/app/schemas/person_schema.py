from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

# Input model (when creating a person)
class PersonCreate(BaseModel):
    unique_face_id: str
    gender: Optional[str] = "unknown"

# Response model (when returning person data)
class PersonResponse(BaseModel):
    id: int
    unique_face_id: str
    gender: str
    first_seen: datetime
    last_seen: datetime

    model_config = ConfigDict(from_attributes=True)

# Full schema with all fields
class PersonSchema(BaseModel):
    id: int
    unique_face_id: str
    gender: str
    age: Optional[int] = None
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    session_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
