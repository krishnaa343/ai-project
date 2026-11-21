# Agent 2 API Reference

## Endpoints

1. **`POST /api/v1/investigations/{id}/agents/competitor/run`**
   - Runs competitor discovery, comparison matrix synthesis, SWOT analysis, and white-space identification.
   - Persists execution state, findings, and evidence sources.
   - Returns complete `CompetitiveIntelligenceReport`.

2. **`GET /api/v1/investigations/{id}/agents/competitor`**
   - Returns execution lifecycle status (`status`, `started_at`, `completed_at`, `current_task`, `has_generated_report`).

3. **`GET /api/v1/investigations/{id}/agents/competitor/report`**
   - Retrieves the full structured `CompetitiveIntelligenceReport`.

4. **`GET /api/v1/investigations/{id}/agents/competitor/findings`**
   - Returns structured `AgentFinding` records discovered by Agent 2.

5. **`GET /api/v1/investigations/{id}/agents/competitor/evidence`**
   - Returns associated external intelligence evidence sources.
