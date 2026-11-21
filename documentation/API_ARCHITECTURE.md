# NEXUS API Architecture (Phase 2 Database Integration)

## Endpoints

All endpoints are versioned with the `/api/v1` prefix.

### 1. Health & Readiness
- **`GET /api/v1/health`**
  - **Response:**
    ```json
    {
      "status": "healthy",
      "application": "NEXUS",
      "version": "1.0.0",
      "environment": "development",
      "database_configured": true,
      "database_connected": false,
      "database_details": "...",
      "qdrant_configured": false,
      "llm_provider": "mock"
    }
    ```
  - *Note: Accurately tests live connectivity and does NOT claim PostgreSQL is connected when it is not reachable.*

### 2. Business Investigations (PostgreSQL Persisted)
- **`GET /api/v1/investigations?skip=0&limit=20`**
  - Queries persisted investigations in PostgreSQL.
  - Supports pagination.
- **`POST /api/v1/investigations`**
  - Validates `BusinessInput`.
  - Persists new `Investigation` entity with unique reference `INV-YYYYMMDD-XXXXXX`.
  - Automatically initializes execution records for all 4 specialist agents.
  - Returns `HTTP 201 Created` with persisted investigation response.
- **`GET /api/v1/investigations/{investigation_id}`**
  - Retrieves investigation details, user inputs, assigned agents, and count of findings from PostgreSQL.
  - Returns `HTTP 404` if not found.

### 3. Specialist Agents Monitoring
- **`GET /api/v1/agents`**
  - Returns registered specialist agents, core questions, deliverables, and development status.
