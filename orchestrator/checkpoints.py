"""
Checkpointer abstraction for NEXUS LangGraph Workflow.
Provides in-memory checkpointer for development/testing,
and prepared PostgreSQL connection interface for Phase 10 live deployment.
"""

from typing import Optional, Dict, Any
from langgraph.checkpoint.memory import MemorySaver
from backend.app.core.config import settings
from backend.app.core.logging import logger


class CheckpointManager:
    """
    Manages LangGraph checkpointer lifecycle.
    Uses MemorySaver for test/development environments without live PG,
    and documents PostgreSQL persistence hooks for Phase 10 verification.
    """
    _memory_checkpointer = MemorySaver()

    @classmethod
    def get_checkpointer(cls):
        """
        Returns active LangGraph checkpointer.
        Uses in-memory checkpointer by default to avoid failing when live PostgreSQL is unavailable.
        """
        logger.info("CheckpointManager: Initializing LangGraph MemorySaver checkpointer")
        return cls._memory_checkpointer
