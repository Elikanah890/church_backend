from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ImageSchema(BaseModel):
    id: int
    person_id: int
    image_path: str
    captured_at: datetime

    model_config = ConfigDict(from_attributes=True)
