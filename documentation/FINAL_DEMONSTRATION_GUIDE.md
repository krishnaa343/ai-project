# NEXUS – Final Demonstration & Operational Runbook

This guide provides the complete, step-by-step procedure for demonstrating and evaluating **NEXUS – Multi-Agent Business Intelligence & Strategic Decision Support System** from end-to-end.

---

## 1. Prerequisites & Environment Setup

Ensure the workspace environment has Python 3.11 and Node.js 18+ installed.

```powershell
# From project root directory
Set-Location "c:\Users\agarw\OneDrive\Desktop\ai project final"

# Verify Python & Node
python --version    # Expected: Python 3.11.x
node --version      # Expected: v18+ / v20+
```

---

## 2. Demonstration Procedure (Step-by-Step)

### Step 1: Start PostgreSQL Server

If PostgreSQL is not already running as a daemon, start the local PostgreSQL service:

```powershell
# Start local PostgreSQL service on port 5432
.\tools\pgsql\bin\pg_ctl.exe -D tools\pgsql\data -l tools\pgsql\server.log start

# Check status
.\tools\pgsql\bin\pg_ctl.exe -D tools\pgsql\data status
```

### Step 2: Verify Database Connectivity & Migrations

Confirm connectivity and ensure database tables are up to date:

```powershell
# Verify connection
.\tools\pgsql\bin\psql.exe -U nexus_user -p 5432 -h 127.0.0.1 -d nexus_db -c "SELECT current_database(), version();"

# Verify Alembic migration status
python -m alembic current
```

Expected output:
```text
001_initial_schema (head)
```

### Step 3: Start the NEXUS FastAPI Backend

In a dedicated terminal window:

```powershell
# Launch backend ASGI server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Step 4: Verify Health and Readiness Endpoints

Verify backend liveness and readiness probes in another terminal or browser:

```powershell
# Health check (Liveness)
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health" | ConvertTo-Json

# Readiness probe (Checks live PostgreSQL connectivity)
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/ready" | ConvertTo-Json
```

Expected response for `/ready`:
```json
{
  "status": "ready",
  "database_connected": true,
  "environment": "production",
  "version": "1.0.0"
}
```

### Step 5: Start the React Frontend Application

In a separate terminal window:

```powershell
Set-Location frontend
npm run dev
```

The frontend will start at: `http://localhost:5173`

### Step 6: Open the Application in Browser

Open Google Chrome or any modern browser and navigate to:
```text
http://localhost:5173
```

You will see the NEXUS Executive Dashboard featuring:
- Live system status badge (healthy/ready).
- Active investigations counter.
- Quick navigation to New Investigation, Reports Repository, and Evidence Explorer.

### Step 7: Review Existing Investigations

1. Click on **Investigations** in the sidebar.
2. Observe the list of persisted investigations loaded directly from PostgreSQL.
3. Note that previously executed investigations persist their status (`COMPLETED` or `PENDING_DISPATCH`).

### Step 8: Submit a New Business Opportunity

1. Click **New Investigation**.
2. Complete the intake form with a sample opportunity:
   - **Business Name**: `Apex Cold Brew Logistics`
   - **Category**: `Food & Beverage`
   - **Location**: `Austin, Texas`
   - **Investment Budget ($)**: `175,000`
   - **Expected Scale**: `SMALL`
   - **Description**: `Direct-to-office cold brew keg delivery and smart dispensing network for high-growth tech campuses.`
   - **Target Audience**: `Corporate workplace experience managers`
3. Click **Submit & Launch Investigation**.

### Step 9: Monitor LangGraph Multi-Agent Orchestration

Watch the multi-agent workflow execute in real time:
- State transitions from `INITIALIZING` to `PARALLEL_EXECUTION`.
- Specialist cards display active processing states for:
  - **Agent 1**: Market & Customer Intelligence
  - **Agent 2**: Competitor & Strategic Intelligence
  - **Agent 3**: Financial Feasibility & Investment
  - **Agent 4**: Operational & Regulatory Intelligence

### Step 10: Inspect Live Specialist Agent Findings

Expand each specialist tab on the Investigation Details page to view:
- **Agent 1**: TAM, SAM, SOM calculations and customer pain points.
- **Agent 2**: Competitor profiles, market share benchmarks, and competitive positioning matrix.
- **Agent 3**: Upfront CAPEX breakdown, recurring OPEX, break-even unit volume, and 3-Year DCF NPV.
- **Agent 4**: Statutory permit schedules, zoning requirements, supplier directory, and 5x5 risk matrix.

### Step 11: Review Cross-Agent Deliberation & Messages

Click on the **Agent Collaboration** section to inspect generated peer messages:
- Challenges to revenue assumptions based on SOM limitations.
- Pricing scrutiny comparing projected margins against competitor pricing.
- Verification of operational overhead inclusion in financial cash flow models.

### Step 12: Review Conflict Detection & Reflection

1. Scroll to the **Detected Conflicts** panel:
   - Identifies any discrepancies between market projections and financial forecasts.
   - Highlights critical funding gaps if CAPEX exceeds investment capital.
2. Review the **Reflection Quality Score**:
   - Displays evaluation score (e.g. `0.92`), reflection decision (`ACCEPT` or `REFINE`), and reasoning.

### Step 13: Review Integrated Feasibility Recommendation

Examine the finalized strategic verdict:
- **Recommendation**: `PROCEED` or `PROCEED_WITH_CONDITIONS`
- **Confidence Score**: e.g., `88%`
- **Executive Summary**: Synthesized narrative across all 4 operational and strategic pillars.
- **Consolidated Action Roadmap**: Phased milestones (Pre-launch, Setup, Regulatory Approval, Commercial Launch).

### Step 14: Generate & Download Executive PDF Report

1. Click **Download Executive PDF Report** (or navigate to Reports Page).
2. ReportLab compiles a publication-grade PDF containing:
   - Cover page with strategic recommendation badge.
   - Comprehensive executive summary.
   - Four domain intelligence sections.
   - Consolidated risk register and mitigation roadmap.
   - Legal disclaimers and methodology.

### Step 15: Download Modular JSON & CSV Exports

From the Reports Page or toolbar, test data exports:
1. **JSON Export**: Full structured assessment payload (`nexus_report_*.json`).
2. **Financial CSV**: CAPEX, OPEX, DCF cash flows (`Nexus_financial_*.csv`).
3. **Risk Register CSV**: 5x5 matrix rankings, probability, impact, and mitigations (`Nexus_risks_*.csv`).
4. **Roadmap CSV**: Phased milestones, responsible roles, and durations (`Nexus_roadmap_*.csv`).
5. **Evidence CSV**: External sources, grounded URLs, and excerpts (`Nexus_evidence_*.csv`).

### Step 16: Demonstrate State Persistence After Backend Restart

1. Stop the FastAPI backend (`Ctrl+C` in backend terminal).
2. Start the backend again:
   ```powershell
   uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
   ```
3. Refresh the browser page on the completed investigation.
4. Confirm all findings, messages, reports, and execution states reload completely from PostgreSQL.

### Step 17: Demonstrate LangGraph Checkpoint Thread Resume

Run the automated checkpoint persistence test to demonstrate thread resume:
```powershell
python scripts/verify_postgresql_persistence.py
```
Confirm the script successfully retrieves saved thread checkpoints and state values without restarting node execution.

---

## 3. Docker Deployment Demonstration

To demonstrate containerized production deployment using Docker Compose:

```powershell
# 1. Build and start all 3 services (PostgreSQL, FastAPI Backend, React Frontend)
docker-compose up --build -d

# 2. View running containers and health checks
docker-compose ps

# 3. View backend logs
docker-compose logs -f backend

# 4. Access frontend through Nginx proxy
Start-Process "http://localhost"

# 5. Clean teardown with persistent volume preserved
docker-compose down
```
