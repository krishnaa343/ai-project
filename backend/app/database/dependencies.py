from typing import Generator
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from backend.app.database.session import SessionLocal
from backend.app.core.logging import logger


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a SQLAlchemy database session per request.
    Handles commit/rollback and ensures safe cleanup without leaking connections.
    """
    if SessionLocal is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured or engine unavailable. Please set DATABASE_URL."
        )

    session = SessionLocal()
    try:
        yield session
    except SQLAlchemyError as exc:
        logger.error(f"Database error during request execution: {exc}")
        session.rollback()
        raise
    except Exception as exc:
        session.rollback()
        raise
    finally:
        session.close()
