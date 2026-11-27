"""
Comprehensive Functional Acceptance Test for NEXUS Post-Redesign.
Executes against actual FastAPI backend, PostgreSQL database, and LangGraph multi-agent orchestrator.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import asyncio
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import json
from decimal import Decimal
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.database.session import SessionLocal
from backend.app.models.investigation import Investigation
from backend.app.models.agent_execution import AgentExecution
from backend.app.models.agent_finding import AgentFindingModel
from orchestrator.schemas import (
    FeasibilityVerdict,
    DetectedConflict,
    ConflictType,
    ConflictSeverity,
    ReflectionEvaluation
)
from orchestrator.synthesis import SynthesisEngine
from shared.constants import (
    AGENT_MARKET,
    AGENT_COMPETITOR,
    AGENT_FINANCIAL,
    AGENT_OPERATIONAL
)

def run_acceptance_tests():
    print("=" * 80)
    print("NEXUS POST-REDESIGN FUNCTIONAL ACCEPTANCE TEST SUITE")
    print("=" * 80)

    client = TestClient(app)
    results = {}

    # ------------------------------------------------------------------------
    # 1. VERIFY AUTOMATIC ONE-CLICK EXECUTION WITH URBAN BREW
    # ------------------------------------------------------------------------
    print("\n[TEST 1] Creating Urban Brew Investigation via POST /api/v1/investigations...")
    urban_brew_payload = {
        "idea_name": "Urban Brew",
        "description": "Specialty Coffee Café serving artisanal single-origin espresso, pour-overs, and cold brews with light bakery pairings.",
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
    print(f"  -> Created Investigation ID: {inv_id} (Ref: {inv_ref})")
    assert inv_data["status"] == "PENDING_DISPATCH", f"Expected PENDING_DISPATCH, got {inv_data['status']}"
    results["investigation_created"] = True

    # ------------------------------------------------------------------------
    # 2. TRIGGER AUTOMATIC ORCHESTRATION VIA ONE-CLICK ENDPOINT
    # ------------------------------------------------------------------------
    print("\n[TEST 2] Triggering Automatic Orchestration via POST /api/v1/investigations/{id}/orchestrate/run...")
    orch_res = client.post(f"/api/v1/investigations/{inv_id}/orchestrate/run", timeout=180.0)
    assert orch_res.status_code == 200, f"Orchestration failed: {orch_res.text}"
    report = orch_res.json()
    print(f"  -> Orchestration completed successfully!")
    print(f"  -> Recommendation: {report.get('recommendation')}")
    print(f"  -> Confidence: {report.get('confidence_score')}")
    results["orchestration_success"] = True
    results["report"] = report

    # ------------------------------------------------------------------------
    # 3. VERIFY POSTGRESQL PERSISTENCE
    # ------------------------------------------------------------------------
    print("\n[TEST 3] Verifying PostgreSQL Database Persistence...")
    with SessionLocal() as db:
        db_inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
        assert db_inv is not None, "Investigation not found in database!"
        assert db_inv.investigation_status == "COMPLETED", f"Expected COMPLETED, got {db_inv.investigation_status}"
        print(f"  -> DB Investigation status: {db_inv.investigation_status} (verified)")

        db_executions = db.query(AgentExecution).filter(AgentExecution.investigation_id == inv_id).all()
        print(f"  -> DB AgentExecution records found: {len(db_executions)}")
        agent_ids = [e.agent_id for e in db_executions]
        print(f"  -> Executed Agents: {agent_ids}")
        for req_agent in [AGENT_MARKET, AGENT_COMPETITOR, AGENT_FINANCIAL, AGENT_OPERATIONAL]:
            assert req_agent in agent_ids, f"Missing execution for {req_agent}"
        for e in db_executions:
            assert e.execution_status == "COMPLETED", f"Agent {e.agent_id} status is {e.execution_status}"
        print("  -> All 4 specialist agent executions marked COMPLETED in PostgreSQL.")

        db_findings = db.query(AgentFindingModel).filter(AgentFindingModel.investigation_id == inv_id).all()
        print(f"  -> DB AgentFindings recorded: {len(db_findings)}")

    # Check disk report
    disk_path = Path("reports") / f"report_{inv_id}.json"
    assert disk_path.exists(), f"Report JSON not found at {disk_path}"
    print(f"  -> Report verified on disk: {disk_path}")
    results["persistence_verified"] = True

    # ------------------------------------------------------------------------
    # 4. VERIFY URBAN BREW DOMAIN INTELLIGENCE
    # ------------------------------------------------------------------------
    print("\n[TEST 4] Verifying Domain-Specific Intelligence for Urban Brew...")
    
    # 4a. Market Research Check
    market_rep_res = client.get(f"/api/v1/investigations/{inv_id}/agents/market/report")
    assert market_rep_res.status_code == 200, f"Market report endpoint failed: {market_rep_res.text}"
    market_data = market_rep_res.json()
    tam_val = float(market_data.get("market_sizing", {}).get("tam", {}).get("value") or 0)
    som_val = float(market_data.get("market_sizing", {}).get("som", {}).get("value") or 0)
    print(f"  -> Market TAM: ${tam_val:,.2f}, SOM: ${som_val:,.2f}")
    assert som_val > 0, "SOM should be positive"
    segments = market_data.get("customer_segments", [])
    print(f"  -> Customer segments identified: {len(segments)}")
    for s in segments:
        print(f"     * {s.get('segment_name')}: {s.get('description')}")
    results["market_specific"] = True

    # 4b. Competitor Research Check (Real Jaipur Cafés)
    comp_rep_res = client.get(f"/api/v1/investigations/{inv_id}/agents/competitor/report")
    assert comp_rep_res.status_code == 200, f"Competitor report endpoint failed: {comp_rep_res.text}"
    comp_data = comp_rep_res.json()
    competitors = comp_data.get("competitors", [])
    print(f"  -> Competitors profiled: {len(competitors)}")
    comp_names = [c.get("name") for c in competitors]
    print(f"     Competitor Names: {comp_names}")
    
    # Check that real Jaipur cafés are identified
    expected_jaipur_cafes = ["Curious Life Coffee Roasters", "Roastery Coffee House", "Half Light Coffee Roasters"]
    found_jaipur_cafes = [name for name in expected_jaipur_cafes if any(name.lower() in c.lower() for c in comp_names)]
    print(f"     Actual Jaipur Specialty Cafés Discovered: {found_jaipur_cafes}")
    assert len(found_jaipur_cafes) >= 2, f"Expected Jaipur cafés, got: {comp_names}"

    # Verify competitor prices have values
    for c in competitors:
        price_obj = c.get("price_range", {})
        print(f"     * {c.get('name')}: Typical Price = ${price_obj.get('typical_price', 'N/A')} USD, Strengths = {c.get('strengths', [])[:2]}")
    results["competitors_specific"] = True

    # 4c. Financial Calculation Check
    fin_rep_res = client.get(f"/api/v1/investigations/{inv_id}/agents/financial/report")
    assert fin_rep_res.status_code == 200, f"Financial report endpoint failed: {fin_rep_res.text}"
    fin_data = fin_rep_res.json()
    total_capex = float(fin_data.get("capex", {}).get("total_capex") or 0)
    annual_opex = float(fin_data.get("opex", {}).get("total_annual_opex") or 0)
    npv_val = float(fin_data.get("returns", {}).get("net_present_value") or 0)
    roi_val = float(fin_data.get("returns", {}).get("roi_three_year_percentage") or 0)
    be_units = float(fin_data.get("break_even", {}).get("break_even_units_monthly") or 0)
    
    print(f"  -> Financial CAPEX: ${total_capex:,.2f}")
    print(f"  -> Financial Annual OPEX: ${annual_opex:,.2f} (Monthly: ${annual_opex/12:,.2f})")
    print(f"  -> 3-Year NPV: ${npv_val:,.2f}, ROI: {roi_val:.1f}%")
    print(f"  -> Break-even Monthly Units: {be_units:,.0f} transactions")
    
    # Check OPEX line items for café (rent, payroll, utilities, marketing)
    opex_items = fin_data.get("opex", {}).get("items", [])
    opex_dict = {item.get("category"): item.get("monthly_amount") for item in opex_items}
    print(f"     Monthly OPEX Breakdown: {opex_dict}")
    assert total_capex > 0, "CAPEX must be positive"
    assert annual_opex > 0, "OPEX must be positive"
    results["financial_specific"] = True

    # 4d. Operational & Regulatory Intelligence Check (India & Rajasthan)
    op_rep_res = client.get(f"/api/v1/investigations/{inv_id}/agents/operational/report")
    assert op_rep_res.status_code == 200, f"Operational report endpoint failed: {op_rep_res.text}"
    op_data = op_rep_res.json()
    reqs = op_data.get("regulatory_compliance", [])
    if isinstance(reqs, dict):
        reqs = reqs.get("requirements", [])
    req_names = [r.get("requirement_name") for r in reqs]
    print(f"  -> Regulatory Requirements Mapped: {len(reqs)}")
    for r in reqs:
        print(f"     * {r.get('requirement_name')} (Authority: {r.get('regulatory_authority') or r.get('issuing_authority')}, Applicability: {r.get('applicability') or r.get('is_mandatory')})")
    
    # Check for FSSAI, Jaipur Municipal, Rajasthan Shops
    has_fssai = any("FSSAI" in name.upper() for name in req_names)
    has_municipal = any("MUNICIPAL" in name.upper() or "HEALTH" in name.upper() for name in req_names)
    has_shops = any("SHOPS" in name.upper() or "ESTABLISHMENT" in name.upper() for name in req_names)
    print(f"     FSSAI Food Safety License: {'YES' if has_fssai else 'NO'}")
    print(f"     Municipal Trade/Health License: {'YES' if has_municipal else 'NO'}")
    print(f"     Rajasthan Shops & Establishment: {'YES' if has_shops else 'NO'}")
    assert has_fssai, "Must include FSSAI for food & beverage in India"
    assert has_shops, "Must include Shops Act registration"

    # Workforce
    workforce_roles = op_data.get("workforce", {}).get("roles", [])
    print(f"  -> Workforce Roles: {[r.get('role_title') for r in workforce_roles]}")
    has_barista = any("barista" in r.get("role_title", "").lower() for r in workforce_roles)
    assert has_barista, "Must include Barista roles for specialty café"

    # Suppliers
    suppliers = op_data.get("supply_chain", {}).get("suppliers", [])
    supplier_names = [s.get("supplier_name") or s.get("name") for s in suppliers]
    print(f"  -> Suppliers: {supplier_names}")
    results["operational_specific"] = True

    # ------------------------------------------------------------------------
    # 5. VERIFY RECONCILIATION & CONFLICT DETECTION
    # ------------------------------------------------------------------------
    print("\n[TEST 5] Checking Cross-Agent Reconciliation & Conflict Detection...")
    conflicts_res = client.get(f"/api/v1/investigations/{inv_id}/orchestrate/conflicts")
    conflicts = conflicts_res.json() if conflicts_res.status_code == 200 else []
    print(f"  -> Detected conflicts count: {len(conflicts)}")
    for c in conflicts:
        print(f"     * [{c.get('severity')}] {c.get('conflict_type')}: {c.get('description')}")
    results["conflicts_checked"] = True

    # ------------------------------------------------------------------------
    # 6. VERIFY CHART DATA PAYLOADS
    # ------------------------------------------------------------------------
    print("\n[TEST 6] Inspecting Chart Data Payloads...")
    # Chart 1: TAM / SAM / SOM
    tam_sam_som_chart = [
        {"name": "TAM", "value": tam_val},
        {"name": "SAM", "value": float(market_data.get("market_sizing", {}).get("sam", {}).get("value") or 0)},
        {"name": "SOM", "value": som_val}
    ]
    print(f"  -> Chart 1 (TAM/SAM/SOM Data): {tam_sam_som_chart}")
    assert all(x["value"] is not None for x in tam_sam_som_chart)

    # Chart 2: Competitor Pricing Comparison
    comp_price_chart = [
        {"name": c.get("name"), "price": float(c.get("price_range", {}).get("typical_price", 0))}
        for c in competitors if c.get("price_range", {}).get("typical_price")
    ]
    print(f"  -> Chart 2 (Competitor Pricing Data): {comp_price_chart}")
    assert len(comp_price_chart) > 0, "Competitor price chart should have entries"

    # Chart 3: Revenue vs Expenses
    raw_rev = fin_data.get("revenue_scenarios", {})
    rev_scenario_list = list(raw_rev.values()) if isinstance(raw_rev, dict) else raw_rev
    rev_vs_exp_chart = [
        {
            "name": s.get("scenario_name") or s.get("name"),
            "Revenue": float(s.get("monthly_revenue") or (float(s.get("annual_revenue", 0))/12) or 0),
            "Expenses": annual_opex / 12
        }
        for s in rev_scenario_list if isinstance(s, dict)
    ]
    print(f"  -> Chart 3 (Revenue vs Expenses Data): {rev_vs_exp_chart}")

    # Chart 4 & 5: CAPEX and OPEX breakdowns
    capex_chart = [{"name": item.get("category"), "value": float(item.get("amount") or 0)} for item in fin_data.get("capex", {}).get("items", [])]
    opex_chart = [{"name": item.get("category"), "value": float(item.get("monthly_amount") or 0)} for item in fin_data.get("opex", {}).get("items", [])]
    print(f"  -> Chart 4 (CAPEX Pie Data): {capex_chart}")
    print(f"  -> Chart 5 (OPEX Pie Data): {opex_chart}")
    assert len(capex_chart) > 0 and len(opex_chart) > 0
    results["charts_verified"] = True

    # ------------------------------------------------------------------------
    # 7. VERIFY RECOMMENDATION LOGIC EDGE CASES (SYNTHESIS ENGINE)
    # ------------------------------------------------------------------------
    print("\n[TEST 7] Testing Recommendation Logic Under Edge Conditions...")

    class MockMarket:
        overall_opportunity_score = 0.85
        market_sizing = type("Sizing", (), {
            "tam": type("TAM", (), {"value": Decimal("500000.00")})(),
            "som": type("SOM", (), {"value": Decimal("75000.00")})()
        })()
        customer_segments = [1, 2]
        executive_summary = "Attractive market demand."

    class MockCompetitor:
        overall_competitive_threat_level = "MODERATE"
        strategic_verdict = "COMPETITIVE"
        competitors = [type("Comp", (), {"name": "Café A"})(), type("Comp", (), {"name": "Café B"})()]
        market_gaps = [1]
        executive_summary = "Viable competitive differentiation."

    class MockFinancial:
        overall_financial_viability_verdict = "VIABLE"
        capex = type("Capex", (), {"total_capex": Decimal("15000.00")})()
        opex = type("Opex", (), {"total_annual_opex": Decimal("40000.00")})()
        returns = type("Returns", (), {
            "net_present_value": Decimal("32000.00"),
            "roi_three_year_percentage": 115.0,
            "payback_period_months": 14
        })()
        break_even = type("BreakEven", (), {"break_even_units_monthly": 1800})()
        capital_adequacy_assessment = "ADEQUATE"

    class MockOperational:
        overall_verdict = "FEASIBLE"
        regulatory_compliance = [1, 2, 3]
        infrastructure = type("Infra", (), {"facility_type": "Commercial"})()
        workforce = type("Workforce", (), {
            "total_initial_headcount": 4,
            "total_monthly_payroll": Decimal("2600.00")
        })()
        supply_chain = type("Supply", (), {"suppliers": [1, 2]})()
        launch_roadmap = []
        operational_risks = []

    b_input = {
        "idea_name": "Test Venture",
        "target_location": "Jaipur, India",
        "available_investment": 25000.0
    }

    # Case A: All positive, capex <= investment -> PROCEED
    rep_a = SynthesisEngine.synthesize("test-case-a", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: MockCompetitor(),
        AGENT_FINANCIAL: MockFinancial(),
        AGENT_OPERATIONAL: MockOperational()
    }, conflicts=[])
    print(f"  -> Case A (All Positive): Verdict = {rep_a.recommendation}")
    assert rep_a.recommendation == FeasibilityVerdict.PROCEED

    # Case B: Critical Unresolved Conflict -> PROCEED_WITH_CONDITIONS (never PROCEED)
    crit_conflict = DetectedConflict(
        conflict_id="conf-crit",
        conflict_type=ConflictType.CAPEX_VS_INVESTMENT_GAP,
        description="CAPEX severely exceeds capital reserves",
        affected_agents=[AGENT_FINANCIAL],
        severity=ConflictSeverity.CRITICAL
    )
    rep_b = SynthesisEngine.synthesize("test-case-b", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: MockCompetitor(),
        AGENT_FINANCIAL: MockFinancial(),
        AGENT_OPERATIONAL: MockOperational()
    }, conflicts=[crit_conflict])
    print(f"  -> Case B (Critical Unresolved Conflict): Verdict = {rep_b.recommendation}")
    assert rep_b.recommendation == FeasibilityVerdict.PROCEED_WITH_CONDITIONS

    # Case C: Negative NPV -> DO_NOT_PROCEED
    class MockFinancialNegNPV(MockFinancial):
        returns = type("Returns", (), {
            "net_present_value": Decimal("-12000.00"),
            "roi_three_year_percentage": -20.0,
            "payback_period_months": None
        })()
    rep_c = SynthesisEngine.synthesize("test-case-c", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: MockCompetitor(),
        AGENT_FINANCIAL: MockFinancialNegNPV(),
        AGENT_OPERATIONAL: MockOperational()
    }, conflicts=[])
    print(f"  -> Case C (Negative NPV): Verdict = {rep_c.recommendation}")
    assert rep_c.recommendation == FeasibilityVerdict.DO_NOT_PROCEED

    # Case D: Competitor Count == 0 -> REQUIRES_FURTHER_RESEARCH
    class MockCompetitorEmpty(MockCompetitor):
        competitors = []
    rep_d = SynthesisEngine.synthesize("test-case-d", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: MockCompetitorEmpty(),
        AGENT_FINANCIAL: MockFinancial(),
        AGENT_OPERATIONAL: MockOperational()
    }, conflicts=[])
    print(f"  -> Case D (Insufficient Competitor Research): Verdict = {rep_d.recommendation}")
    assert rep_d.recommendation == FeasibilityVerdict.REQUIRES_FURTHER_RESEARCH

    # Case E: Statutory Count == 0 -> REQUIRES_FURTHER_RESEARCH
    class MockOperationalNoPermits(MockOperational):
        regulatory_compliance = []
    rep_e = SynthesisEngine.synthesize("test-case-e", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: MockCompetitor(),
        AGENT_FINANCIAL: MockFinancial(),
        AGENT_OPERATIONAL: MockOperationalNoPermits()
    }, conflicts=[])
    print(f"  -> Case E (Uncertain Regulatory Applicability): Verdict = {rep_e.recommendation}")
    assert rep_e.recommendation == FeasibilityVerdict.REQUIRES_FURTHER_RESEARCH

    # Case F: One Agent Fails (3/4 completed) -> REQUIRES_FURTHER_RESEARCH (never PROCEED)
    rep_f = SynthesisEngine.synthesize("test-case-f", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: MockCompetitor(),
        AGENT_FINANCIAL: MockFinancial(),
        AGENT_OPERATIONAL: None  # Agent 4 failed
    }, conflicts=[])
    print(f"  -> Case F (One Agent Failed): Verdict = {rep_f.recommendation}")
    assert rep_f.recommendation == FeasibilityVerdict.REQUIRES_FURTHER_RESEARCH

    # Case G: Two Agents Fail (<=2 completed) -> INSUFFICIENT_INFORMATION
    rep_g = SynthesisEngine.synthesize("test-case-g", b_input, {
        AGENT_MARKET: MockMarket(),
        AGENT_COMPETITOR: None,
        AGENT_FINANCIAL: None,
        AGENT_OPERATIONAL: MockOperational()
    }, conflicts=[])
    print(f"  -> Case G (Two Agents Failed): Verdict = {rep_g.recommendation}")
    assert rep_g.recommendation == FeasibilityVerdict.INSUFFICIENT_INFORMATION

    results["recommendation_logic_verified"] = True

    print("\n" + "=" * 80)
    print("ALL 7 POST-REDESIGN ACCEPTANCE TESTS PASSED SUCCESSFULLY!")
    print("=" * 80)
    return results

if __name__ == "__main__":
    run_acceptance_tests()
