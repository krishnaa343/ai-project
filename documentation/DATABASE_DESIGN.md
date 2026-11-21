# Database Design (PostgreSQL - Phase 2)

Key Entity Relational Models:
1. `users`: System users and credentials.
2. `investigations`: Business concepts, scale, location, status.
3. `agent_executions`: Agent run metadata, timestamps, errors.
4. `agent_findings`: Evidence, calculations, confidence, and risks.
5. `inter_agent_messages`: Cross-agent communication log.
6. `llm_usage_records`: Investigation token accounting and cost tracking.
7. `feasibility_reports`: Final synthesized evaluations and PDF export records.
