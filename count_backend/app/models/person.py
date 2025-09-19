# app/models/person.py
from sqlalchemy import Column, Integer, String, TIMESTAMP, LargeBinary, ForeignKey
from .base import Base
from sqlalchemy.sql import func

class Person(Base):
    __tablename__ = "persons_new"

    id = Column(Integer, primary_key=True, autoincrement=True)
    unique_face_id = Column(String(255), unique=True, nullable=False)
    gender = Column(String(50), default="unknown")
    embedding = Column(LargeBinary, nullable=True)
    age = Column(Integer, nullable=True)
    first_seen = Column(TIMESTAMP, server_default=func.now())
    last_seen = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 🔹 Link to sessions table
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"))
