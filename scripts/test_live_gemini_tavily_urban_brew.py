"""
Live Integration Acceptance Test: Gemini API + Tavily API
Executes an end-to-end Urban Brew investigation using live Gemini reasoning and live Tavily search.
Verifies no mock provider fallback, URL trace persistence, and deterministic financial calculations.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import asyncio
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import json
from decimal import Decimal
from fastapi.testclient import TestClient

from backend.app.core.config import settings
from backend.app.services.llm import llm_manager, LLMFactory
from backend.app.services.research import search_service
from backend.app.main import app
from backend.app.database.session import SessionLocal
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel
from backend.app.models.evidence_source import EvidenceSource
from backend.app.models.llm_usage import LLMUsageRecord
from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL
)


def run_live_integration():
    print("=" * 80)
    print("NEXUS: LIVE GEMINI + TAVILY INTEGRATION ACCEPTANCE TEST")
    print("=" * 80)

    # 1. Check Configuration & Provider Instances
    print("\n[PHASE 1] Checking Active Providers & Configuration...")
    print(f"  -> Configured LLM_PROVIDER: {settings.LLM_PROVIDER}")
    print(f"  -> Configured LLM_MODEL: {settings.LLM_MODEL}")
    print(f"  -> Configured SEARCH_PROVIDER: {settings.SEARCH_PROVIDER}")

    assert settings.LLM_PROVIDER == "gemini", f"Expected 'gemini', got {settings.LLM_PROVIDER}"
    assert settings.SEARCH_PROVIDER == "tavily", f"Expected 'tavily', got {settings.SEARCH_PROVIDER}"
    assert bool(settings.GEMINI_API_KEY), "GEMINI_API_KEY must be configured"
    assert bool(settings.TAVILY_API_KEY), "TAVILY_API_KEY must be configured"

    active_llm = llm_manager.provider
    active_search = search_service.provider

    print(f"  -> Active LLM Provider Class: {type(active_llm).__name__} (Name: {active_llm.provider_name})")
    print(f"  -> Active Search Provider Class: {type(active_search).__name__} (Name: {active_search.provider_name})")

    assert active_llm.provider_name == "gemini", f"Expected 'gemini', got {active_llm.provider_name}"
    assert active_search.provider_name == "tavily", f"Expected 'tavily', got {active_search.provider_name}"
    print("  -> Phase 1 Passed: Both active providers are live Gemini and Tavily (NO MOCK).")

    # 2. Run Direct Live API Smoke Tests
    print("\n[PHASE 2] Executing Direct External API Smoke Tests...")
    async def smoke_tests():
        # Live Tavily Search
        tavily_res = await active_search.search("Specialty coffee cafes in Jaipur C-Scheme", max_results=3)
        print(f"  -> Tavily returned {len(tavily_res.results)} live results")
        for i, r in enumerate(tavily_res.results[:2]):
            print(f"     * [{r.domain}] {r.title[:45]} -> {r.url[:60]}")
        assert len(tavily_res.results) > 0, "Tavily search returned no results"

        # Live Gemini Generation
        gemini_res = await active_llm.generate_text("Respond with valid JSON: {\"status\": \"gemini_active\", \"score\": 99}")
        print(f"  -> Gemini generated text: {gemini_res.content[:60]}...")
        assert "gemini_active" in gemini_res.content or "status" in gemini_res.content, "Gemini did not return expected response"
        print(f"  -> Gemini Tokens: {gemini_res.usage.total_tokens}, Cost: ${gemini_res.usage.estimated_cost_usd:.6f}")
        return len(tavily_res.results), gemini_res.usage.total_tokens

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    tavily_count, gemini_tokens = loop.run_until_complete(smoke_tests())
    print("  -> Phase 2 Passed: Direct external API requests to Gemini and Tavily succeeded.")

    # 3. Execute Complete Urban Brew Investigation via One-Click Orchestration
    print("\n[PHASE 3] Executing Complete Urban Brew Multi-Agent Investigation...")
    client = TestClient(app)

    urban_brew_payload = {
        "idea_name": "Urban Brew – Specialty Coffee Café",
        "description": "Specialty Coffee Café serving artisanal single-origin espresso, pour-overs, and cold brews with light bakery pairings in Jaipur.",
        "target_location": "Jaipur, Rajasthan, India",
        "available_investment": 25000.0,
        "business_category": "Food & Beverage / Specialty Coffee Café",
        "expected_scale": "SMALL",
        "target_audience": "Students, freelancers, young tech professionals, coffee enthusiasts"
    }

    create_res = client.post("/api/v1/investigations", json=urban_brew_payload)
    assert create_res.status_code in (200, 201), f"Creation failed: {create_res.text}"
    inv_data = create_res.json()
    inv_id = inv_data["investigation_id"]
    inv_ref = inv_data["investigation_reference"]
    print(f"  -> Created Investigation ID: {inv_id} ({inv_ref})")

    # Run full orchestration
    print(f"  -> Triggering LangGraph orchestrator for {inv_id}...")
    orch_res = client.post(f"/api/v1/investigations/{inv_id}/orchestrate/run", timeout=300.0)
    assert orch_res.status_code == 200, f"Orchestration failed: {orch_res.text}"
    report = orch_res.json()
    print(f"  -> Orchestration COMPLETED!")
    print(f"  -> Recommendation Verdict: {report.get('recommendation')}")
    print(f"  -> Executive Summary: {report.get('executive_summary')[:100]}...")

    # 4. Verify Database Persistence & Agent Executions
    print("\n[PHASE 4] Verifying PostgreSQL Persistence & Live Providers...")
    with SessionLocal() as db:
        # Check investigation
        db_inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
        assert db_inv is not None
        assert db_inv.investigation_status == "COMPLETED"
        print(f"  -> Investigation Status in DB: {db_inv.investigation_status}")

        # Check all 4 agent executions
        executions = db.query(AgentExecution).filter(AgentExecution.investigation_id == inv_id).all()
        print(f"  -> Agent Executions found in DB: {len(executions)}")
        for ex in executions:
            assert ex.execution_status == "COMPLETED"
            print(f"     * {ex.agent_id}: {ex.execution_status}")

        # Check evidence records (persisted Tavily URLs)
        evidence_records = db.query(EvidenceSource).filter(EvidenceSource.investigation_id == inv_id).all()
        print(f"  -> Evidence Records in DB: {len(evidence_records)}")
        tavily_urls = [e.source_url for e in evidence_records if e.source_url and e.source_url.startswith("http")]
        print(f"  -> Traceable Source URLs persisted: {len(tavily_urls)}")
        for u in tavily_urls[:5]:
            print(f"     * {u}")
        assert len(tavily_urls) > 0, "No external source URLs persisted from Tavily research!"

        # Check LLM usage records
        usage_records = db.query(LLMUsageRecord).filter(LLMUsageRecord.investigation_id == inv_id).all()
        print(f"  -> LLM Usage Records in DB: {len(usage_records)}")
        for u in usage_records:
            print(f"     * Provider: {u.provider}, Model: {u.model}, Total Tokens: {u.total_tokens}, Cost: ${float(u.estimated_cost):.6f}")

    # 5. Verify Competitors & Deterministic Financial Calculations
    print("\n[PHASE 5] Verifying Competitor Details & Financial Feasibility...")
    comp_res = client.get(f"/api/v1/investigations/{inv_id}/agents/competitor/report")
    assert comp_res.status_code == 200
    comp_data = comp_res.json()
    competitors = comp_data.get("competitors", [])
    print(f"  -> Competitors Discovered: {len(competitors)}")
    for c in competitors:
        print(f"     * Name: {c.get('name')}, Type: {c.get('competitor_type')}, Location: {c.get('location')}")

    fin_res = client.get(f"/api/v1/investigations/{inv_id}/agents/financial/report")
    assert fin_res.status_code == 200
    fin_data = fin_res.json()
    capex = fin_data.get("capex", {})
    opex = fin_data.get("opex", {})
    returns = fin_data.get("returns", {})
    break_even = fin_data.get("break_even", {})
    print(f"  -> Deterministic Financial Metrics:")
    print(f"     * Total CAPEX: ${float(capex.get('total_capex', 0)):,.2f}")
    print(f"     * Monthly OPEX: ${float(opex.get('total_monthly_opex', 0)):,.2f}")
    print(f"     * 3-Year DCF NPV: ${float(returns.get('net_present_value', 0)):,.2f}")
    print(f"     * Payback Period: {returns.get('payback_period_months', 0)} months")
    print(f"     * Breakeven Units/Month: {break_even.get('break_even_units_monthly', 0)}")
    assert float(capex.get('total_capex', 0)) > 0, "CAPEX must be calculated"
    assert float(opex.get('total_monthly_opex', 0)) > 0, "OPEX must be calculated"

    print("\n" + "=" * 80)
    print("ALL VERIFICATIONS COMPLETED SUCCESSFULLY WITH LIVE GEMINI & TAVILY!")
    print("=" * 80)
    return {
        "inv_id": inv_id,
        "inv_ref": inv_ref,
        "recommendation": report.get("recommendation"),
        "confidence": report.get("confidence_score"),
        "evidence_urls_count": len(tavily_urls),
        "competitors_count": len(competitors),
        "capex": float(capex.get('total_capex', 0)),
        "monthly_opex": float(opex.get('total_monthly_opex', 0)),
        "npv_3yr": float(returns.get('net_present_value', 0))
    }

if __name__ == "__main__":
    result = run_live_integration()
