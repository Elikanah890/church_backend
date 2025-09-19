from sqlalchemy import Column, Integer, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .base import Base  # <- use shared Base
from .session import Session  # <- import Session first

class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"))

    # Existing counts
    male_count = Column(Integer, default=0)
    female_count = Column(Integer, default=0)
    total_count = Column(Integer, default=0)

    # New columns matching your DB
    boy_child_count = Column(Integer, default=0)
    girl_child_count = Column(Integer, default=0)
    unknown_count = Column(Integer, default=0)

    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationship to session
    session = relationship("Session", backref="analytics")
