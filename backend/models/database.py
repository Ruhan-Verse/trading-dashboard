import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.models import Base

_raw_url = os.environ.get("DATABASE_URL", "sqlite:///trading.db")

# Supabase and Render emit "postgres://" (deprecated) or "postgresql://".
# psycopg3's SQLAlchemy dialect requires the "postgresql+psycopg://" prefix.
if _raw_url.startswith("postgres://"):
    _raw_url = "postgresql+psycopg://" + _raw_url[len("postgres://"):]
elif _raw_url.startswith("postgresql://"):
    _raw_url = "postgresql+psycopg://" + _raw_url[len("postgresql://"):]

DATABASE_URL = _raw_url
_is_sqlite = DATABASE_URL.startswith("sqlite")

_engine_kwargs: dict = {"echo": False}
if _is_sqlite:
    # check_same_thread is a SQLite-only option; not valid for PostgreSQL
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    # Validates connections before use; important for Render's connection recycling
    _engine_kwargs["pool_pre_ping"] = True

engine = create_engine(DATABASE_URL, **_engine_kwargs)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
