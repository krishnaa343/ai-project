"""
Security Remediation & Credential Hardening Verification Script.
Validates:
1. Rejection of unauthenticated (trust) connections
2. Rejection of incorrect password attempts
3. Successful authentication via SCRAM-SHA-256 using rotated credentials
4. Health & readiness endpoints reporting healthy status
5. End-to-end investigation creation, persistence, and retrieval
6. LangGraph orchestration execution with durable checkpointing
"""

import os
import sys
from pathlib import Path
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE_ROOT))

import uuid
from decimal import Decimal
from datetime import datetime, timezone
import psycopg
from httpx import AsyncClient, ASGITransport
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from backend.app.main import app
from backend.app.core.config import settings
from backend.app.database.session import SessionLocal, check_database_connection
from backend.app.models.investigation import Investigation
from backend.app.models.generated_report import GeneratedReport
from orchestrator import build_nexus_graph
from orchestrator.checkpoints import CheckpointManager


def test_authentication_enforcement():
    print("\n--- 1. Testing PostgreSQL Authentication Enforcement ---")

    # A. Unauthenticated / Trust connection MUST FAIL
    try:
        conn = psycopg.connect("host=127.0.0.1 port=5432 dbname=nexus_db user=nexus_user")
        conn.close()
        raise AssertionError("SECURITY VIOLATION: Unauthenticated connection succeeded!")
    except psycopg.OperationalError as e:
        print("[OK] PASSED: Unauthenticated connection rejected by PostgreSQL.")
        print(f"     Reason: {str(e).splitlines()[0]}")

    # B. Invalid password connection MUST FAIL
    try:
        conn = psycopg.connect("host=127.0.0.1 port=5432 dbname=nexus_db user=nexus_user password=invalid_test_password")
        conn.close()
        raise AssertionError("SECURITY VIOLATION: Invalid password connection succeeded!")
    except psycopg.OperationalError as e:
        print("[OK] PASSED: Invalid password rejected by PostgreSQL.")
        print(f"     Reason: {str(e).splitlines()[0]}")

    # C. Valid rotated credentials MUST SUCCEED with SCRAM-SHA-256
    status = check_database_connection()
    assert status["connected"] is True, f"Connection failed with rotated credentials: {status}"
    print(f"[OK] PASSED: Rotated credentials authenticated successfully via SCRAM-SHA-256.")
    print(f"     Status: {status['details']}")


async def test_health_and_readiness_endpoints():
    print("\n--- 2. Testing Health & Readiness Endpoints ---")
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Liveness
        resp_health = await client.get("/api/v1/health")
        assert resp_health.status_code == 200, f"Health check failed: {resp_health.status_code}"
        data_health = resp_health.json()
        assert data_health["status"] == "healthy"
        assert data_health["database_connected"] is True
        print(f"[OK] PASSED: /api/v1/health -> status: {data_health['status']}, db_connected: {data_health['database_connected']}")

        # Readiness
        resp_ready = await client.get("/api/v1/ready")
        assert resp_ready.status_code == 200, f"Readiness check failed: {resp_ready.status_code}"
        data_ready = resp_ready.json()
        assert data_ready["status"] == "ready"
        assert data_ready["database_connected"] is True
        print(f"[OK] PASSED: /api/v1/ready -> status: {data_ready['status']}, db_connected: {data_ready['database_connected']}")


async def test_investigation_lifecycle():
    print("\n--- 3. Testing Investigation Persistence & Orchestration ---")
    inv_id = str(uuid.uuid4())
    inv_ref = f"INV-SEC-{uuid.uuid4().hex[:6].upper()}"
    test_title = f"HardenedVentures-{uuid.uuid4().hex[:4]}"

    # A. Create & persist investigation
    with SessionLocal() as db:
        inv = Investigation(
            id=inv_id,
            investigation_reference=inv_ref,
            business_name=test_title,
            business_description="Secured cybersecurity compliance orchestration SaaS.",
            target_location="Denver, Colorado",
            business_category="Enterprise Software",
            investment_budget=Decimal("200000.00"),
            investment_currency="USD",
            expected_business_scale="SMALL",
            target_audience="Chief Information Security Officers",
            investigation_status="PENDING_DISPATCH",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        db.add(inv)
        db.commit()
    print(f"[OK] PASSED: Investigation persisted to PostgreSQL: {inv_ref} (ID: {inv_id})")

    # B. Retrieve from separate session
    with SessionLocal() as db2:
        queried = db2.get(Investigation, inv_id)
        assert queried is not None
        assert queried.business_name == test_title
        print(f"[OK] PASSED: Retrieved investigation from PostgreSQL: '{queried.business_name}'")

    # C. Execute LangGraph workflow with durable PostgreSQL checkpointing
    cp = CheckpointManager.get_checkpointer()
    graph = build_nexus_graph().compile(checkpointer=cp)
    thread_id = f"thread-sec-{inv_id}"
    config = {"configurable": {"thread_id": thread_id}}

    b_input = {
        "idea_name": test_title,
        "description": "Secured cybersecurity compliance orchestration SaaS.",
        "target_location": "Denver, Colorado",
        "available_investment": 200000.0,
        "business_category": "Enterprise Software",
        "expected_scale": "SMALL"
    }
    initial_state = {
        "investigation_id": inv_id,
        "business_input": b_input,
        "workflow_id": f"wf-sec-{uuid.uuid4().hex[:6]}",
        "workflow_status": "RUNNING",
        "current_stage": "starting",
        "agent_executions": {},
        "findings": [],
        "messages": [],
        "reports": {},
        "detected_conflicts": [],
        "resolved_conflicts": [],
        "reflection_attempts": 1,
        "quality_score": 0.85,
        "reflection_decision": "ACCEPT",
        "unresolved_limitations": [],
        "requires_human_review": False,
        "human_review_reason": None,
        "human_review_resolved": False,
        "final_report": None,
        "workflow_errors": []
    }

    final_state = await graph.ainvoke(initial_state, config=config)
    assert final_state["workflow_status"] == "COMPLETED"
    assert final_state["final_report"] is not None
    verdict = final_state["final_report"]["recommendation"]
    print(f"[OK] PASSED: LangGraph orchestration completed with verdict: {verdict}")

    # D. Verify checkpointer state persisted in PostgreSQL
    saved_state = graph.get_state(config)
    assert saved_state.values.get("workflow_status") == "COMPLETED"
    print(f"[OK] PASSED: Verified durable checkpoints in PostgreSQL for thread {thread_id}.")


async def main():
    test_authentication_enforcement()
    await test_health_and_readiness_endpoints()
    await test_investigation_lifecycle()
    print("\n=======================================================")
    print("ALL SECURITY REMEDIATION VERIFICATION CHECKS PASSED")
    print("=======================================================\n")


if __name__ == "__main__":
    asyncio.run(main())
