# Agent 1 API Reference

## Endpoints

1. **`POST /api/v1/investigations/{id}/agents/market/run`**
   - Triggers the 7-stage market research pipeline.
   - Computes deterministic TAM/SAM/SOM.
   - Persists findings to `agent_findings` table.
   - Persists evidence sources to `evidence_sources` table.
   - Updates `agent_executions` table status from `PENDING` -> `RUNNING` -> `COMPLETED`.
   - Returns the complete `MarketOpportunityReport`.

2. **`GET /api/v1/investigations/{id}/agents/market`**
   - Returns execution lifecycle status (`status`, `started_at`, `completed_at`, `current_task`, `has_generated_report`).

3. **`GET /api/v1/investigations/{id}/agents/market/report`**
   - Retrieves the full structured `MarketOpportunityReport`.

4. **`GET /api/v1/investigations/{id}/agents/market/findings`**
   - Returns structured `AgentFinding` records discovered by Agent 1.

5. **`GET /api/v1/investigations/{id}/agents/market/evidence`**
   - Returns verifiable evidence sources collected during research.
