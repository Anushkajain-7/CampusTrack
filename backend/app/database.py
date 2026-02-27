import os
import time
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./campustrack.db",
)

# Retry logic for waiting on Postgres readiness
engine = None
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
for attempt in range(15):
    try:
        engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        break
    except Exception:
        if attempt < 14:
            print(f"[DB] Waiting for DB (attempt {attempt + 1}/15)...")
            time.sleep(2)
        else:
            engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
