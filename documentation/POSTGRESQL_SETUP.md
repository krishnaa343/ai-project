# PostgreSQL Installation & Configuration Guide for NEXUS

NEXUS requires a PostgreSQL 14+ database for persistent multi-agent business intelligence evaluations.

---

## 1. Environment Status

- **Operating System:** Windows 11 / Windows Server
- **Default Port:** `5432`
- **Driver:** `SQLAlchemy 2.x` with `psycopg` (Psycopg 3 binary)
- **Database Name:** `nexus_db`

---

## 2. Option A: Run via Docker (Recommended & Fastest)

If you have Docker Desktop installed, launch PostgreSQL with a single command:

```bash
docker run -d \
  --name nexus-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=nexus_db \
  -p 5432:5432 \
  postgres:16-alpine
```

Verify the container is running:
```bash
docker ps
```

---

## 3. Option B: Native Windows Installation

1. Download the official PostgreSQL installer from EnterpriseDB:
   - URL: `https://www.enterprisedb.com/downloads/postgres-postgresql-downloads`
   - Select version 16.x or 15.x for Windows x86-64.
2. Run the graphical installer:
   - Accept the default installation directory: `C:\Program Files\PostgreSQL\16`
   - Set password for superuser `postgres` (e.g. `postgres`).
   - Keep default port: `5432`.
   - Locale: Default.
3. Once installation completes, open PowerShell or Command Prompt:
   ```powershell
   & "C:\Program Files\PostgreSQL\16\bin\psql.exe" -U postgres -c "CREATE DATABASE nexus_db;"
   ```

---

## 4. Option C: Install via Winget (Command Line)

If running Windows Terminal with Administrator privileges:

```powershell
winget install PostgreSQL.PostgreSQL.16 --silent
```

---

## 5. Configure NEXUS Environment

Create or edit `.env` in the project root:

```env
# PostgreSQL Connection (SQLAlchemy 2.x + Psycopg 3)
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/nexus_db
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20
DATABASE_POOL_TIMEOUT=30
```

---

## 6. Run Alembic Migrations

Once PostgreSQL is running and `DATABASE_URL` is set:

```powershell
# Windows PowerShell
$env:PYTHONPATH="."
alembic upgrade head
```

This automatically provisions all 8 relational tables:
1. `users`
2. `investigations`
3. `agent_executions`
4. `agent_findings`
5. `agent_messages`
6. `evidence_sources`
7. `llm_usage_records`
8. `generated_reports`

To rollback a migration:
```powershell
alembic downgrade -1
```

---

## 7. Verify Connectivity

Start the NEXUS backend server:
```powershell
uvicorn backend.app.main:app --port 8000 --reload
```

In another terminal, test the health check endpoint:
```powershell
curl http://127.0.0.1:8000/api/v1/health
```

Expected response when PostgreSQL is connected:
```json
{
  "status": "healthy",
  "application": "NEXUS",
  "version": "1.0.0",
  "environment": "development",
  "database_configured": true,
  "database_connected": true,
  "database_details": "PostgreSQL connection live and responsive",
  "qdrant_configured": false,
  "llm_provider": "mock"
}
```
