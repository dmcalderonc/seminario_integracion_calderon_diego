# app/infrastructure/db/database_mp.py
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.infrastructure.config_mp import settings_mp

connect_args = {}
if settings_mp.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine_mp = create_engine(settings_mp.database_url, connect_args=connect_args)
SessionLocal_mp = sessionmaker(autocommit=False, autoflush=False, bind=engine_mp)


class Base_mp(DeclarativeBase):
    """Base declarativa de SQLAlchemy — detalle de infraestructura (Frameworks & Drivers)."""


def get_db_mp() -> Generator[Session, None, None]:
    db = SessionLocal_mp()
    try:
        yield db
    finally:
        db.close()
