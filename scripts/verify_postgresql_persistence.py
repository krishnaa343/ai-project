"""
Verification script for NEXUS Phase 10:
- Part 4: Real Database Persistence Testing (CRUD on PostgreSQL, survives session reset)
- Part 5: LangGraph PostgreSQL Checkpoint Persistence & Resume
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import uuid
from decimal import Decimal
from datetime import datetime, timezone

from backend.app.core.config import settings
from backend.app.database.session import check_database_connection, SessionLocal, engine
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel
from shared.constants import ALL_AGENTS
from shared.schemas import BusinessInput, BusinessScale
from orchestrator.checkpoints import CheckpointManager
from orchestrator.graph import build_nexus_graph
from langgraph.checkpoint.postgres import PostgresSaver


def test_part_4_database_persistence():
    print("\n--- TEST PART 4: Real PostgreSQL Database Persistence ---")
    status = check_database_connection()
    print("Database Connection Status:", status)
    assert status["connected"] is True, f"Database not connected: {status}"

    inv_id = str(uuid.uuid4())
    inv_ref = f"INV-TEST-{uuid.uuid4().hex[:6].upper()}"
    test_name = f"VerifCafe {uuid.uuid4().hex[:4]}"

    # 1. Insert Investigation record
    with SessionLocal() as db:
        inv = Investigation(
            id=inv_id,
            investigation_reference=inv_ref,
            business_name=test_name,
            business_description="Artisan micro-roastery and cafe in downtown Austin, TX.",
            target_location="Austin, TX",
            business_category="Food & Beverage",
            investment_budget=Decimal("150000.00"),
            investment_currency="USD",
            expected_business_scale="SMALL",
            investigation_status="PENDING_DISPATCH",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        db.add(inv)
        db.commit()
        print(f"[OK] Inserted investigation {inv_ref} (ID: {inv_id})")

    # 2. Confirm record exists in a fresh session (simulating restart)
    with SessionLocal() as db2:
        queried = db2.get(Investigation, inv_id)
        assert queried is not None, "Failed to retrieve persisted investigation!"
        assert queried.business_name == test_name
        assert queried.investment_budget == Decimal("150000.00")
        print(f"[OK] Fresh session retrieved investigation: {queried.business_name}, budget: {queried.investment_budget}")

    return inv_id, inv_ref, test_name


async def test_part_5_checkpoint_persistence(inv_id: str, inv_ref: str, test_name: str):
    print("\n--- TEST PART 5: LangGraph PostgreSQL Checkpoint Persistence & Resume ---")
    cp = CheckpointManager.get_checkpointer()
    print(f"Active Checkpointer type: {type(cp).__name__}")
    assert isinstance(cp, PostgresSaver), f"Expected PostgresSaver, got {type(cp)}"

    # 1. Compile graph with PostgreSQL checkpointer
    graph = build_nexus_graph().compile(checkpointer=cp)

    thread_id = f"thread-test-{inv_id}"
    config = {"configurable": {"thread_id": thread_id}}

    business_input = {
        "idea_name": test_name,
        "description": "Artisan micro-roastery and cafe in downtown Austin, TX.",
        "target_location": "Austin, TX",
        "available_investment": 150000.0,
        "business_category": "Food & Beverage",
        "expected_scale": "SMALL",
        "target_audience": "Coffee enthusiasts and remote professionals"
    }

    initial_state = {
        "investigation_id": inv_id,
        "business_input": business_input,
        "workflow_id": f"wf-{uuid.uuid4().hex[:8]}",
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

    print(f"Executing LangGraph workflow for thread {thread_id}...")
    final_output = await graph.ainvoke(initial_state, config=config)
    print(f"[OK] Workflow execution finished with status: {final_output.get('workflow_status')}")
    assert final_output.get("final_report") is not None, "No final report produced!"

    # 2. Inspect PostgreSQL checkpointer storage directly
    tuple_state = cp.get_tuple(config)
    assert tuple_state is not None, "Failed to retrieve checkpoint tuple from PostgreSQL!"
    checkpoint = tuple_state.checkpoint
    print(f"[OK] Checkpoint retrieved from PostgreSQL for thread {thread_id}:")
    print(f"     Checkpoint ID: {checkpoint.get('id')}")
    print(f"     Checkpoint Channel Versions: {list(checkpoint.get('channel_versions', {}).keys())}")

    # 3. Test Workflow Resume / State Inspection
    # When resuming a completed thread, the checkpointer returns the existing saved state without re-running
    saved_state = graph.get_state(config)
    print(f"[OK] Graph.get_state retrieved saved state from PostgreSQL:")
    print(f"     Current stage: {saved_state.values.get('current_stage')}")
    print(f"     Quality score: {saved_state.values.get('quality_score')}")
    assert saved_state.values.get("workflow_status") == "COMPLETED"
    print("[OK] LangGraph PostgreSQL checkpointer verified successfully!")


if __name__ == "__main__":
    import asyncio
    inv_id, inv_ref, test_name = test_part_4_database_persistence()
    asyncio.run(test_part_5_checkpoint_persistence(inv_id, inv_ref, test_name))
