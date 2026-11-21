import pytest
from datetime import datetime, timezone
from decimal import Decimal
import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.database.base import Base
from backend.app.models.user import User
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel
from backend.app.models.agent_message import AgentMessageModel
from backend.app.models.evidence_source import EvidenceSource
from backend.app.models.llm_usage import LLMUsageRecord
from backend.app.models.generated_report import GeneratedReport
from backend.app.services.cost_service import CostTrackerService


@pytest.fixture(scope="function")
def db_session():
    """
    Unit test session fixture isolating schema execution with an in-memory SQL backend.
    Preserves developer's real PostgreSQL database from accidental truncation.
    """
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


def test_investigation_and_agent_execution_relationships(db_session):
    inv_id = str(uuid.uuid4())
    inv = Investigation(
        id=inv_id,
        investigation_reference="INV-TEST-001",
        business_name="Autonomous Agro Drone",
        business_description="Crop monitoring with multispectral imaging.",
        target_location="Midwest, USA",
        business_category="AgriTech",
        investment_budget=Decimal("120000.00"),
        investment_currency="USD",
        expected_business_scale="SMALL",
        investigation_status="PENDING_DISPATCH",
    )
    db_session.add(inv)

    exec_record = AgentExecution(
        id=str(uuid.uuid4()),
        investigation_id=inv_id,
        agent_id="agent_1_market_customer",
        execution_status="RUNNING",
        current_task="Analyzing regional corn & soy farm hectares"
    )
    db_session.add(exec_record)
    db_session.commit()

    retrieved = db_session.query(Investigation).filter_by(id=inv_id).first()
    assert retrieved is not None
    assert retrieved.business_name == "Autonomous Agro Drone"
    assert retrieved.investment_budget == Decimal("120000.00")
    assert len(retrieved.agent_executions) == 1
    assert retrieved.agent_executions[0].agent_id == "agent_1_market_customer"


def test_agent_finding_persistence(db_session):
    inv_id = str(uuid.uuid4())
    inv = Investigation(
        id=inv_id,
        investigation_reference="INV-TEST-002",
        business_name="Cybersecurity Auditing AI",
        business_description="Automated SOC2 compliance analyzer.",
        target_location="Global",
        business_category="Cybersecurity",
        investment_budget=Decimal("50000.00"),
        investigation_status="IN_PROGRESS"
    )
    db_session.add(inv)

    finding = AgentFindingModel(
        id=str(uuid.uuid4()),
        finding_reference="FIND-001",
        investigation_id=inv_id,
        agent_id="agent_1_market_customer",
        finding_type="MARKET_OPPORTUNITY",
        domain="Compliance Automation",
        title="High compliance audit demand among seed-stage startups",
        description="Over 40% of B2B startups struggle with SOC2 preparation costs.",
        evidence=["Industry Gartner survey 2026"],
        calculations={"tam": 1400000000, "cagr": 0.165},
        assumptions=["Regulatory scrutiny remains stringent"],
        confidence=0.91,
        risk_category="LOW"
    )
    db_session.add(finding)
    db_session.commit()

    retrieved_finding = db_session.query(AgentFindingModel).filter_by(finding_reference="FIND-001").first()
    assert retrieved_finding is not None
    assert retrieved_finding.confidence == 0.91
    assert retrieved_finding.calculations["tam"] == 1400000000
    assert retrieved_finding.investigation.business_name == "Cybersecurity Auditing AI"


def test_agent_message_persistence(db_session):
    inv_id = str(uuid.uuid4())
    inv = Investigation(
        id=inv_id,
        investigation_reference="INV-TEST-003",
        business_name="Logistics Routing Bot",
        business_description="Last-mile fleet routing optimization.",
        target_location="Chicago, IL",
        business_category="Logistics",
        investment_budget=Decimal("75000.00"),
        investigation_status="IN_PROGRESS"
    )
    db_session.add(inv)

    msg = AgentMessageModel(
        id=str(uuid.uuid4()),
        investigation_id=inv_id,
        sender_agent_id="agent_1_market_customer",
        recipient_agent_id="agent_3_financial_feasibility",
        message_type="SHARE_FINANCIAL_ASSUMPTION",
        subject="Projected customer acquisition cost (CAC)",
        message_content={"estimated_cac_usd": 420.0, "payback_months": 5},
        message_status="DELIVERED"
    )
    db_session.add(msg)
    db_session.commit()

    retrieved_msg = db_session.query(AgentMessageModel).filter_by(investigation_id=inv_id).first()
    assert retrieved_msg is not None
    assert retrieved_msg.recipient_agent_id == "agent_3_financial_feasibility"
    assert retrieved_msg.message_content["estimated_cac_usd"] == 420.0


def test_llm_usage_cost_persistence(db_session):
    inv_id = str(uuid.uuid4())
    inv = Investigation(
        id=inv_id,
        investigation_reference="INV-TEST-004",
        business_name="B2B Procurement Optimizer",
        business_description="Autonomous RFQ analysis.",
        target_location="New York, NY",
        business_category="Enterprise",
        investment_budget=Decimal("90000.00"),
        investigation_status="IN_PROGRESS"
    )
    db_session.add(inv)
    db_session.commit()

    tracker = CostTrackerService()
    record = tracker.record_usage(
        investigation_id=inv_id,
        agent_id="agent_1_market_customer",
        model="gpt-4o-mini",
        prompt_tokens=2500,
        completion_tokens=600,
        provider="mock",
        db=db_session
    )

    assert record.total_calls == 1
    assert record.total_tokens == 3100

    # Verify record in DB
    persisted_usage = db_session.query(LLMUsageRecord).filter_by(investigation_id=inv_id).first()
    assert persisted_usage is not None
    assert persisted_usage.input_tokens == 2500
    assert persisted_usage.output_tokens == 600
    assert persisted_usage.total_tokens == 3100
    assert persisted_usage.estimated_cost > 0
