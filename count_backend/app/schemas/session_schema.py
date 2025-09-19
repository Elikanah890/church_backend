from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class SessionCreate(BaseModel):
    session_name: str

class SessionResponse(BaseModel):
    id: int
    session_name: str
    start_time: datetime
    end_time: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
