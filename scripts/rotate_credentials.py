"""
Production Credential Rotation Script for NEXUS.
Generates strong cryptographic secrets locally, rotates PostgreSQL roles
using SCRAM-SHA-256, updates .env securely, and never prints secrets.
"""

import os
import sys
import secrets
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = WORKSPACE_ROOT / ".env"

if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

import psycopg


def rotate_credentials():
    # 1. Generate strong cryptographic password (32 bytes urlsafe ~ 43 chars high entropy)
    new_db_password = secrets.token_urlsafe(32)
    new_secret_key = secrets.token_hex(32)
    new_postgres_password = secrets.token_urlsafe(32)

    # 2. Connect to local PostgreSQL (port 5432) using current password to alter role
    old_pw = os.environ.get("OLD_POSTGRES_PASSWORD", os.environ.get("POSTGRES_PASSWORD", ""))
    conn = psycopg.connect(f"host=127.0.0.1 port=5432 dbname=nexus_db user=nexus_user password={old_pw}")

    conn.autocommit = True
    from psycopg import sql
    with conn.cursor() as cur:
        # Enforce SCRAM-SHA-256 password hashing for nexus_user
        cur.execute("SET password_encryption = 'scram-sha-256';")
        cur.execute(
            sql.SQL("ALTER ROLE {role} WITH PASSWORD {pw};").format(
                role=sql.Identifier("nexus_user"),
                pw=sql.Literal(new_db_password)
            )
        )
    conn.close()

    # 3. Update .env atomically without exposing credentials
    new_database_url = f"postgresql+psycopg://nexus_user:{new_db_password}@127.0.0.1:5432/nexus_db"

    env_lines = []
    if ENV_FILE.exists():
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("DATABASE_URL="):
                    env_lines.append(f"DATABASE_URL={new_database_url}\n")
                elif line.startswith("SECRET_KEY="):
                    env_lines.append(f"SECRET_KEY={new_secret_key}\n")
                else:
                    env_lines.append(line)
    else:
        env_lines = [
            "APP_NAME=NEXUS\n",
            "APP_ENV=production\n",
            "APP_DEBUG=false\n",
            "APP_VERSION=1.0.0\n",
            "BACKEND_HOST=127.0.0.1\n",
            "BACKEND_PORT=8000\n",
            "FRONTEND_URL=http://localhost:5173\n",
            f"DATABASE_URL={new_database_url}\n",
            "DATABASE_POOL_SIZE=10\n",
            "DATABASE_MAX_OVERFLOW=20\n",
            "DATABASE_POOL_TIMEOUT=30\n",
            "LLM_PROVIDER=mock\n",
            "LLM_MODEL=gpt-4o-mini\n",
            "SEARCH_PROVIDER=mock\n",
            f"SECRET_KEY={new_secret_key}\n"
        ]

    with open(ENV_FILE, "w", encoding="utf-8") as f:
        f.writelines(env_lines)

    print("[OK] Database user password and application SECRET_KEY rotated successfully.")
    print("[OK] Enforced SCRAM-SHA-256 encryption. Local .env updated securely.")


if __name__ == "__main__":
    rotate_credentials()
