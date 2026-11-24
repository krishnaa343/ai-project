"""
Checkpointer abstraction for NEXUS LangGraph Workflow.
Provides production-grade durable PostgreSQL checkpointer (NexusDurablePostgresSaver)
when DATABASE_URL is configured, with transparent fallback to MemorySaver
for isolated testing and development environments without PostgreSQL.
Supports both synchronous (invoke) and asynchronous (ainvoke) execution models.
"""

from typing import Optional, Dict, Any, Sequence, AsyncIterator
import psycopg
from psycopg.rows import dict_row
from langgraph.checkpoint.base import BaseCheckpointSaver, CheckpointTuple, Checkpoint, CheckpointMetadata, ChannelVersions
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.postgres import PostgresSaver
from backend.app.core.config import settings
from backend.app.core.logging import logger


class NexusDurablePostgresSaver(PostgresSaver):
    """
    Durable PostgreSQL Checkpoint Saver supporting both synchronous
    and asynchronous LangGraph runtime engines.
    """
    async def aget_tuple(self, config: Dict[str, Any]) -> Optional[CheckpointTuple]:
        return self.get_tuple(config)

    async def aput(
        self,
        config: Dict[str, Any],
        checkpoint: Checkpoint,
        metadata: CheckpointMetadata,
        new_versions: ChannelVersions,
    ) -> Dict[str, Any]:
        return self.put(config, checkpoint, metadata, new_versions)

    async def aput_writes(
        self,
        config: Dict[str, Any],
        writes: Sequence[tuple[str, Any]],
        task_id: str,
        task_path: str = "",
    ) -> None:
        return self.put_writes(config, writes, task_id, task_path)

    async def alist(
        self,
        config: Optional[Dict[str, Any]],
        *,
        filter: Optional[Dict[str, Any]] = None,
        before: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
    ) -> AsyncIterator[CheckpointTuple]:
        for item in self.list(config, filter=filter, before=before, limit=limit):
            yield item


class CheckpointManager:
    """
    Manages LangGraph checkpointer lifecycle.
    Uses NexusDurablePostgresSaver for durable persistence across restarts when live PostgreSQL
    is configured, and MemorySaver for isolated test suites.
    """
    _memory_checkpointer = MemorySaver()
    _postgres_checkpointer: Optional[BaseCheckpointSaver] = None
    _pg_conn: Optional[psycopg.Connection] = None

    @classmethod
    def get_checkpointer(cls) -> BaseCheckpointSaver:
        """
        Returns active LangGraph checkpointer.
        Returns durable NexusDurablePostgresSaver if PostgreSQL is configured, else MemorySaver.
        """
        if settings.DATABASE_URL and "postgres" in settings.DATABASE_URL.lower():
            if cls._postgres_checkpointer is not None and cls._pg_conn is not None and not cls._pg_conn.closed:
                return cls._postgres_checkpointer

            try:
                raw_url = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
                cls._pg_conn = psycopg.connect(
                    raw_url,
                    autocommit=True,
                    prepare_threshold=0,
                    row_factory=dict_row
                )
                cls._postgres_checkpointer = NexusDurablePostgresSaver(cls._pg_conn)
                cls._postgres_checkpointer.setup()
                logger.info("CheckpointManager: Initialized durable PostgreSQL checkpointer (NexusDurablePostgresSaver)")
                return cls._postgres_checkpointer
            except Exception as e:
                logger.warning(f"CheckpointManager: Failed to initialize PostgreSQL checkpointer: {e}. Falling back to MemorySaver.")
                return cls._memory_checkpointer

        logger.info("CheckpointManager: Initializing LangGraph MemorySaver checkpointer")
        return cls._memory_checkpointer

    @classmethod
    def reset(cls):
        """Resets cached instances (used in test teardown)."""
        if cls._pg_conn and not cls._pg_conn.closed:
            try:
                cls._pg_conn.close()
            except Exception:
                pass
        cls._pg_conn = None
        cls._postgres_checkpointer = None
        cls._memory_checkpointer = MemorySaver()
