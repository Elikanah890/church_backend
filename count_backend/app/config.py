import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ------------------------------
# 1️⃣ MySQL Database Configuration
# ------------------------------
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Elkanahbaha%402007")  # '@' replaced by %40
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "count_db")

DATABASE_URL = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLAlchemy engine & session
engine = create_engine(DATABASE_URL, echo=True, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

# Base class for models
Base = declarative_base()

# ------------------------------
# 2️⃣ Other Configurations
# ------------------------------
IMAGE_STORAGE_DIR = os.getenv("IMAGE_STORAGE_DIR", "./images")  # Where snapshots will be stored
ALLOWED_GENDERS = ["male", "female", "girl child", "boy child"]
# app/config.py
DATABASE_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Elkanahbaha%402007",  # Use raw @, not %40
    "database": "count_db"
}
