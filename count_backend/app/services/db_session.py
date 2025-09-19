# app/services/db_session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from typing import Generator

# ------------------------------
# DATABASE CONFIGURATION
# ------------------------------
DATABASE_URL = "mysql+pymysql://root:Elkanahbaha%402007@localhost/count_db"
engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=10, max_overflow=20)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ------------------------------
# CONTEXT MANAGER FOR INTERNAL USE
# ------------------------------
@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Context manager for DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------------
# DEPENDENCY FOR FASTAPI ROUTES
# ------------------------------
def get_db() -> Generator[Session, None, None]:
    """Dependency for FastAPI routes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
