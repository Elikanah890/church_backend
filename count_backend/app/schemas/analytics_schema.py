from pydantic import BaseModel, ConfigDict
from datetime import datetime

class AnalyticsSchema(BaseModel):
    id: int
    session_id: int
    male_count: int
    female_count: int
    total_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
