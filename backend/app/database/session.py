from typing import Optional
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from backend.app.core.config import settings
from backend.app.core.logging import logger

# Global engine and session factory
engine = None
SessionLocal = None

if settings.DATABASE_URL:
    try:
        # PostgreSQL with psycopg (e.g. postgresql+psycopg://...)
        engine = create_engine(
            settings.DATABASE_URL,
            pool_size=settings.DATABASE_POOL_SIZE,
            max_overflow=settings.DATABASE_MAX_OVERFLOW,
            pool_timeout=settings.DATABASE_POOL_TIMEOUT,
            pool_pre_ping=True,  # Test connections for liveness before checkout
            echo=settings.APP_DEBUG and False,
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        logger.info(f"SQLAlchemy engine initialized for: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'configured DB'}")
    except Exception as e:
        logger.error(f"Failed to initialize SQLAlchemy engine: {e}")
        engine = None
        SessionLocal = None
else:
    logger.info("DATABASE_URL is not configured. Database operations will report unconfigured/unavailable.")


def check_database_connection() -> dict:
    """
    Verifies actual live connectivity to PostgreSQL without crashing the app.
    Does not falsely report connected when credentials fail or server is down.
    """
    if not engine or not SessionLocal:
        return {
            "configured": bool(settings.DATABASE_URL),
            "connected": False,
            "details": "DATABASE_URL not configured or engine failed to initialize"
        }
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1;"))
            row = result.fetchone()
            if row and row[0] == 1:
                return {
                    "configured": True,
                    "connected": True,
                    "details": "PostgreSQL connection live and responsive"
                }
            return {
                "configured": True,
                "connected": False,
                "details": "Unexpected ping query response"
            }
    except Exception as e:
        logger.warning(f"Database connection check failed: {e}")
        # Sanitize details to prevent exposing connection credentials or internal system paths
        return {
            "configured": True,
            "connected": False,
            "details": "Connection failed (server unreachable or authentication error)"
        }
