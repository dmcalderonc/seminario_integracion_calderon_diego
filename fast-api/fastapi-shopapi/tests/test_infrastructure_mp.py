# tests/test_infrastructure_mp.py
from sqlalchemy import text

from app.infrastructure.db.database_mp import SessionLocal_mp, engine_mp


def test_database_engine_connects_mp():
    with engine_mp.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        assert result.scalar() == 1


def test_session_local_usable_mp():
    db = SessionLocal_mp()
    try:
        assert db.execute(text("SELECT 1")).scalar() == 1
    finally:
        db.close()
