# NEXUS – Multi-Agent Business Intelligence & Strategic Decision Support System

> **Phase 1: Project Foundation & System Architecture**

NEXUS is an AI-powered enterprise business intelligence and strategic decision support platform. Its primary purpose is to evaluate business opportunities before individuals or organizations commit capital.

A user enters a proposed venture concept, target location, available investment capital, business category, and expected scale. Four specialized AI agents independently evaluate the opportunity from distinct professional viewpoints, and their findings are unified through an evidence-based multi-agent workflow.

---

## 1. The Four Specialist Agents

1. **Agent 1 – Market & Customer Intelligence Agent**
   - **Owner:** Main Developer
   - **Core Question:** *Is there a real market for this business?*
   - **Responsibilities:** Industry research, customer segmentation, TAM/SAM/SOM estimation, demand & growth trends, customer needs, market opportunity report.
2. **Agent 2 – Competitor & Strategic Intelligence Agent**
   - **Owner:** Team Member 1 (Separate Repository: `https://github.com/harshveercoder/ai_agent.git`)
   - **Core Question:** *How can this business compete successfully?*
   - **Responsibilities:** Competitor profiling, product/service comparison, SWOT, pricing/positioning, market gaps, differentiation strategies.
3. **Agent 3 – Financial Feasibility & Investment Agent**
   - **Owner:** Team Member 1 (Separate Repository: `https://github.com/harshveercoder/ai_agent.git`)
   - **Core Question:** *Can this business generate sustainable returns?*
   - **Responsibilities:** Initial capex, opex, deterministic revenue modeling, break-even calculations, ROI & payback periods, financial risk & sensitivity analysis.
4. **Agent 4 – Operational & Regulatory Intelligence Agent**
   - **Owner:** Main Developer (Planned Phase 4)
   - **Core Question:** *Can this business be established and operated?*
   - **Responsibilities:** Regulatory compliance, licensing, location & workforce assessment, supply chain dependencies, operational risk matrix, launch roadmap.

---

## 2. Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS, React Router v6, Lucide React, Axios.
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, Pydantic Settings, Uvicorn.
- **Orchestration:** LangGraph, LangChain Core abstractions.
- **Database (Phase 2):** PostgreSQL + SQLAlchemy 2.0 + Alembic.
- **Vector Search (Phase 3):** Qdrant.
- **Testing:** Pytest, Pytest-Asyncio, HTTPX.

---

## 3. Directory Structure

```
ai project final/
├── frontend/                     # React + Vite + Tailwind UI
│   ├── src/
│   │   ├── components/           # Sidebar, TopNav, Reusable UI
│   │   ├── layouts/              # AppLayout
│   │   ├── pages/                # Dashboard, New Investigation, Details, Agents, Reports, Settings
│   │   ├── services/             # Axios API client
│   │   ├── App.jsx
│   │   └── main.jsx
├── backend/                      # FastAPI Python Application
│   ├── app/
│   │   ├── api/routes/           # Health, Investigations, Agents
│   │   ├── core/                 # Config (Pydantic Settings), Logging
│   │   ├── middleware/           # Centralized Exception Handlers
│   │   ├── schemas/              # API Schemas
│   │   ├── services/             # Centralized LLM Service, Cost Tracking
│   │   └── main.py               # FastAPI Entrypoint
│   └── tests/                    # Backend verification suite
├── agents/                       # Specialist Agents
│   ├── base_agent.py             # Abstract BaseNexusAgent interface
│   ├── market_intelligence/      # Agent 1 implementation
│   ├── competitor_intelligence/  # Agent 2 (Reference to external repo)
│   ├── financial_feasibility/    # Agent 3 (Reference to external repo)
│   └── operational_regulatory/   # Agent 4 (Specification)
├── orchestrator/                 # LangGraph Multi-Agent Orchestration
│   ├── state.py                  # Shared InvestigationState
│   └── graph.py                  # Workflow transition definitions
├── shared/                       # Cross-domain contracts
│   ├── schemas.py                # AgentFinding, AgentExecution, BusinessInput
│   ├── messages.py               # AgentMessage, MessageType
│   ├── constants.py              # Platform constants & default model pricing
│   └── exceptions.py             # Custom domain exceptions
├── documentation/                # Architectural specifications
├── .env.example                  # Environment configuration template
├── .gitignore                    # Git exclusions
├── requirements.txt              # Python dependencies
└── README.md
```

---

## 4. Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm

### Backend Setup
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the FastAPI server:
   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   ```
4. Verify backend health:
   ```bash
   curl http://127.0.0.1:8000/api/v1/health
   ```

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   npm install
   ```
2. Start the Vite development server:
   ```bash
   npm run dev
   ```
3. Open `http://localhost:5173` in your browser.

---

## 5. Verification & Testing

Run the automated backend test suite:
```bash
pytest backend/tests/ -v
```

Run the frontend production build:
```bash
cd frontend && npm run build
```

---

## 6. Project Roadmap

- [x] **Phase 1: Project Foundation & System Architecture** (Completed)
- [ ] **Phase 2: PostgreSQL Persistence, Database Models & Alembic Migrations**
- [ ] **Phase 3: Agent 1 (Market & Customer) Deep Implementation & Web Search**
- [ ] **Phase 4: Agent 2 & Agent 3 External Code Audit & Integration**
- [ ] **Phase 5: Agent 4 (Operational & Regulatory) Implementation**
- [ ] **Phase 6: LangGraph Multi-Agent Orchestration & Final PDF Reporting**
