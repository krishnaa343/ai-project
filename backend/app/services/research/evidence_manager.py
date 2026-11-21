import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select

from backend.app.models.evidence_source import EvidenceSource
from backend.app.services.research.research_models import EvidenceItem, EvidenceType
from backend.app.services.research.research_utils import extract_domain, normalize_url
from backend.app.core.logging import logger


class EvidenceManager:
    """
    Centralized Evidence Management Service.
    Persists and audits external research sources, associating them with investigations
    and individual structured findings.
    """

    @staticmethod
    def record_evidence(
        investigation_id: str,
        agent_id: str,
        source_title: str,
        source_url: str,
        source_excerpt: Optional[str] = None,
        source_type: EvidenceType = EvidenceType.SEARCH_SNIPPET,
        finding_id: Optional[str] = None,
        publication_date: Optional[datetime] = None,
        db: Optional[Session] = None
    ) -> EvidenceItem:
        """Create a validated EvidenceItem and persist it to PostgreSQL if db session provided."""
        evidence_id = str(uuid.uuid4())
        norm_url = normalize_url(source_url)
        domain = extract_domain(norm_url)
        now = datetime.now(timezone.utc)

        item = EvidenceItem(
            evidence_id=evidence_id,
            investigation_id=investigation_id,
            finding_id=finding_id,
            agent_id=agent_id,
            source_title=source_title,
            source_url=norm_url,
            source_domain=domain,
            source_type=source_type,
            source_excerpt=source_excerpt[:2000] if source_excerpt else None,
            retrieved_at=now,
            publication_date=publication_date
        )

        if db is not None:
            try:
                db_model = EvidenceSource(
                    id=evidence_id,
                    investigation_id=investigation_id,
                    finding_id=finding_id,
                    agent_id=agent_id,
                    source_title=source_title,
                    source_url=norm_url,
                    source_domain=domain,
                    source_type=source_type.value,
                    source_excerpt=source_excerpt[:2000] if source_excerpt else None,
                    publication_date=publication_date,
                    retrieved_at=now
                )
                db.add(db_model)
                db.commit()
                logger.debug(f"Persisted EvidenceSource {evidence_id} for investigation {investigation_id}")
            except Exception as e:
                logger.warning(f"Failed to persist EvidenceSource: {e}")
                db.rollback()

        return item

    @staticmethod
    def list_evidence_for_investigation(
        investigation_id: str,
        db: Session
    ) -> List[EvidenceItem]:
        """Retrieve all recorded evidence citations for an investigation from the database."""
        stmt = select(EvidenceSource).where(EvidenceSource.investigation_id == investigation_id)
        records = db.scalars(stmt).all()
        return [
            EvidenceItem(
                evidence_id=r.id,
                investigation_id=r.investigation_id,
                finding_id=r.finding_id,
                agent_id=r.agent_id,
                source_title=r.source_title,
                source_url=r.source_url,
                source_domain=r.source_domain,
                source_type=EvidenceType(r.source_type) if r.source_type in EvidenceType.__members__ else EvidenceType.SEARCH_SNIPPET,
                source_excerpt=r.source_excerpt,
                retrieved_at=r.retrieved_at,
                publication_date=r.publication_date
            )
            for r in records
        ]


evidence_manager = EvidenceManager()
