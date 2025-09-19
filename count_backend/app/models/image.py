# app/models/image.py
from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from .base import Base  # <- use shared Base

# Existing table for compatibility
class Image(Base):
    __tablename__ = "images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    person_id = Column(Integer, ForeignKey("persons_new.id", ondelete="CASCADE"))  # <-- link to persons_new
    image_path = Column(String(255), nullable=False)
    captured_at = Column(TIMESTAMP, server_default=func.now())


# ✅ New table for Option C / images_new
class ImageNew(Base):
    __tablename__ = "images_new"

    id = Column(Integer, primary_key=True, autoincrement=True)
    person_id = Column(Integer, ForeignKey("persons_new.id", ondelete="CASCADE"))
    image_path = Column(String(255), nullable=False)
    captured_at = Column(TIMESTAMP, server_default=func.now())
