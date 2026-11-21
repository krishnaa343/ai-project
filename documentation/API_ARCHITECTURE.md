# API Architecture

FastAPI backend with structured versioning (`/api/v1`):
- `GET /api/v1/health`: Real application & integration status.
- `GET /api/v1/investigations`: List registered feasibility investigations.
- `POST /api/v1/investigations`: Submit and validate a new venture concept.
- `GET /api/v1/investigations/{id}`: Detailed investigation status and findings.
- `GET /api/v1/agents`: Specialist agents roster and readiness status.
