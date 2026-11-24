# NEXUS – Multi-Agent Business Intelligence & Strategic Decision Support System

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Backend Tests](https://img.shields.io/badge/pytest-104%20passed-success.svg)]()
[![Python](https://img.shields.io/badge/python-3.11-blue.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111.0-teal.svg)]()
[![LangGraph](https://img.shields.io/badge/LangGraph-1.2.24-orange.svg)]()
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16.3-blue.svg)]()
[![React](https://img.shields.io/badge/React-19.3-cyan.svg)]()
[![Readiness](https://img.shields.io/badge/status-PRODUCTION__READY-brightgreen.svg)]()

NEXUS is an enterprise-grade, multi-agent strategic intelligence and business decision support system. It evaluates commercial business opportunities before capital commitment through four autonomous specialist AI agents orchestrated by a centralized LangGraph workflow, backed by durable PostgreSQL checkpointing, mathematical financial calculators, and institutional reporting.

---

## 1. System Architecture

```mermaid
flowchart TD
    subgraph "Client Layer"
        UI["React 19 Frontend (Vite + TailwindCSS)"]
    end

    subgraph "API & Gateway Layer"
        API["FastAPI Production ASGI Gateway"]
        PROBE["/api/v1/health & /api/v1/ready Probes"]
    end

    subgraph "Persistence Layer"
        DB[("PostgreSQL 16 (psycopg3)")]
        CP[("LangGraph Checkpoints & Blobs")]
    end

    subgraph "LangGraph Orchestration Engine"
        ORCH["StateGraph Workflow"]
        A1["Agent 1: Market & Customer"]
        A2["Agent 2: Competitor & Strategy"]
        A3["Agent 3: Financial Feasibility"]
        A4["Agent 4: Operational & Regulatory"]
        
        CD["Deterministic Conflict Detector (6 Rules)"]
        CH["Communication Hub (Peer Messages)"]
        RE["Reflection Engine (Quality >= 0.85)"]
        SE["Synthesis Engine"]
    end

    subgraph "Reporting & Export Engine"
        PDF["ReportLab PDF Generator"]
        EXPORTS["CSV & JSON Serializers"]
    end

    UI -->|REST API| API
    API --> ORCH
    API --> DB
    ORCH -.->|Durable State| CP
    ORCH --> A1 & A2 & A3 & A4
    A1 & A2 & A3 & A4 --> CD --> CH --> RE --> SE
    SE --> API
    API --> PDF & EXPORTS
```

---

## 2. The Four Specialist Agents

1. **Agent 1 – Market & Customer Intelligence**
   - **Domain**: Industry demand, TAM/SAM/SOM estimation, customer persona segmentation, willingness-to-pay, and market opportunity reporting.
2. **Agent 2 – Competitor & Strategic Intelligence**
   - **Domain**: Competitor profiling (Direct, Indirect, Entrants), 2D Price vs. Value positioning, Porter's Five Forces, and SWOT synthesis.
3. **Agent 3 – Financial Feasibility & Investment**
   - **Domain**: Deterministic `Decimal` calculations, upfront CAPEX, recurring OPEX, unit break-even volume, 3-Year DCF Net Present Value (NPV), Newton-Raphson IRR, and 1,000-run Monte Carlo simulation.
4. **Agent 4 – Operational & Regulatory Intelligence**
   - **Domain**: Statutory permits & licensing schedules, commercial facility sizing, workforce staffing plans, critical supplier networks, 5x5 quantitative Risk Matrix, and phased pre-launch roadmap.

---

## 3. Technology Stack

- **Backend Gateway**: FastAPI, Uvicorn (ASGI), Pydantic v2, Pydantic Settings.
- **Multi-Agent Orchestration**: LangGraph 1.2.24, LangChain Core, `langgraph-checkpoint-postgres`.
- **Database & Persistence**: PostgreSQL 16.3, SQLAlchemy 2.1 (Async & Sync), Alembic 1.20, `psycopg` 3.3.
- **Reporting & Exports**: ReportLab 5.1 (Publication PDF), Python standard library CSV & JSON serializers.
- **Frontend SPA**: React 19, Vite, TailwindCSS, React Router v7, Lucide Icons, Axios.
- **Testing & Verification**: Pytest, Pytest-Asyncio, HTTPX (104 automated tests).

---

## 4. Quickstart Guide

### Prerequisites
- Python 3.11.x
- Node.js 18+ / 20+
- PostgreSQL 16 (local installation, bundled tools, or Docker)

### Option A: Local Native Execution

1. **Clone & Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env if using custom database credentials
   ```

2. **Install Backend Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start PostgreSQL Server**:
   ```powershell
   # If using bundled portable PostgreSQL:
   .\tools\pgsql\bin\pg_ctl.exe -D tools\pgsql\data -l tools\pgsql\server.log start
   ```

4. **Apply Database Migrations**:
   ```bash
   python -m alembic upgrade head
   ```

5. **Start FastAPI Backend**:
   ```bash
   uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

6. **Start React Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open `http://localhost:5173` in your browser.

---

### Option B: Docker Container Deployment

Deploy the entire production stack (PostgreSQL 16, FastAPI Backend, React Frontend + Nginx) with a single command:

```bash
docker-compose up --build -d
```

Access services:
- **Frontend SPA**: `http://localhost` (Port 80)
- **API Documentation**: `http://localhost:8000/docs`
- **Readiness Health Check**: `http://localhost:8000/api/v1/ready`

To stop containers while preserving persistent database data:
```bash
docker-compose down
```

---

## 5. Automated Verification & Testing

Run the complete test suite across all 10 phases:

```bash
# Run 104 automated regression tests
python -m pytest backend/tests/ -v

# Run live database persistence verification
python scripts/verify_postgresql_persistence.py

# Run database disaster recovery (pg_dump / pg_restore) verification
python scripts/backup_restore.py

# Run end-to-end multi-agent test and 5 orchestration acceptance scenarios
python scripts/verify_e2e_and_scenarios.py

# Run frontend production build
cd frontend && npm run build
```

---

## 6. Project Documentation Directory

- **[System Architecture](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/SYSTEM_ARCHITECTURE.md)**
- **[Phase 10 Production Verification Report](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/PHASE_10_PRODUCTION_VERIFICATION.md)**
- **[Final Demonstration Guide](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/FINAL_DEMONSTRATION_GUIDE.md)**
- **[Project Completion Report (Phases 1-10)](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/PROJECT_COMPLETION_REPORT.md)**
- **[Agent 1 Market Intelligence](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/AGENT_1_MARKET_INTELLIGENCE.md)**
- **[Agent 2 Competitor Intelligence](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/AGENT_2_COMPETITOR_INTELLIGENCE.md)**
- **[Phase 6 Financial Feasibility](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/PHASE_6_FINANCIAL_FEASIBILITY_AGENT.md)**
- **[Phase 7 Operational & Regulatory](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/PHASE_7_OPERATIONAL_REGULATORY_AGENT.md)**
- **[Phase 8 LangGraph Orchestration](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/PHASE_8_LANGGRAPH_ORCHESTRATION.md)**
- **[Phase 9 Frontend & Reporting](file:///c:/Users/agarw/OneDrive/Desktop/ai%20project%20final/documentation/PHASE_9_FRONTEND_REPORTING.md)**

---

## 7. License

Proprietary enterprise strategic intelligence software. Built for decision support and capital allocation analysis.
