# Database Design & PostgreSQL Persistence Specification

## 1. Relational Entities (SQLAlchemy 2.x ORM)

### A. `users`
- Stores user accounts and system access.
- Columns: `id` (UUID), `email` (Unique, indexed), `full_name`, `is_active`, `created_at`, `updated_at`.

### B. `investigations`
- Core entity storing venture proposals.
- Columns: `id` (UUID), `investigation_reference` (Unique, indexed, e.g. `INV-20261121-XXXXXX`), `user_id` (FK to users), `business_name`, `business_description`, `target_location`, `country`, `business_category`, `investment_budget` (Numeric 15,2), `investment_currency` (Default USD), `expected_business_scale`, `additional_information`, `target_audience`, `investigation_status` (Indexed), `created_at`, `updated_at`.

### C. `agent_executions`
- Tracks execution lifecycle of each of the four agents per investigation.
- Columns: `id`, `investigation_id` (FK, Cascade), `agent_id` (Indexed), `execution_status`, `current_task`, `started_at`, `completed_at`, `error_message`, `created_at`, `updated_at`.

### D. `agent_findings`
- Stores structured domain findings discovered by agents.
- Columns: `id`, `finding_reference` (Unique), `investigation_id` (FK, Cascade), `agent_execution_id` (FK, Set Null), `agent_id`, `finding_type`, `domain`, `title`, `description`, `evidence` (JSON/JSONB), `calculations` (JSON/JSONB), `assumptions` (JSON/JSONB), `confidence` (Float 0.0-1.0), `uncertainty_explanation`, `risk_category` (Indexed), `suggested_next_action`, `created_at`, `updated_at`.

### E. `agent_messages`
- Inter-agent coordination and conflict resolution signals.
- Columns: `id`, `investigation_id` (FK, Cascade), `sender_agent_id`, `recipient_agent_id` (Nullable for broadcast), `message_type`, `subject`, `message_content` (JSON/JSONB), `related_finding_id`, `message_status`, `created_at`, `updated_at`.

### F. `evidence_sources`
- Traceable external research sources and citations.
- Columns: `id`, `investigation_id` (FK, Cascade), `finding_id` (FK, Set Null), `agent_id`, `source_title`, `source_url`, `source_domain`, `source_type`, `source_excerpt`, `publication_date`, `retrieved_at`, `created_at`, `updated_at`.

### G. `llm_usage_records`
- Token consumption and cost accounting per call/investigation.
- Columns: `id`, `investigation_id` (FK, Cascade), `agent_id`, `provider`, `model`, `input_tokens`, `output_tokens`, `total_tokens`, `estimated_cost` (Numeric 10,6), `request_status`, `created_at`, `updated_at`.

### H. `generated_reports`
- Metadata for synthesized evaluation reports and artifacts.
- Columns: `id`, `investigation_id` (FK, Cascade), `report_type`, `report_title`, `file_path`, `report_status`, `generated_at`, `created_at`, `updated_at`.

---

## 2. PostgreSQL Setup & Migration Guide

### Prerequisites
1. Install PostgreSQL 14+ on the host or run via Docker:
   ```bash
   docker run -d --name nexus-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=nexus_db -p 5432:5432 postgres:16-alpine
   ```
2. Configure `.env`:
   ```env
   DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/nexus_db
   ```
3. Run Alembic migrations:
   ```bash
   alembic upgrade head
   ```
4. To rollback migrations:
   ```bash
   alembic downgrade -1
   ```
