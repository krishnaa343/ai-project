"""
PostgreSQL Setup & Lifecycle Manager for NEXUS Phase 10
Downloads official PostgreSQL 16 Windows binaries (EnterpriseDB),
initializes data cluster, starts local service on port 5432,
creates nexus_user and nexus_db, and verifies connectivity.
"""
import os
import sys
import subprocess
import time
import zipfile
import urllib.request
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = WORKSPACE_ROOT / "tools"
PG_DIR = TOOLS_DIR / "pgsql"
PG_BIN = PG_DIR / "bin"
PG_DATA = PG_DIR / "data"
LOG_FILE = PG_DIR / "server.log"
ZIP_PATH = TOOLS_DIR / "postgresql-16.3-1-windows-x64-binaries.zip"
DOWNLOAD_URL = "https://get.enterprisedb.com/postgresql/postgresql-16.3-1-windows-x64-binaries.zip"

DB_USER = "nexus_user"
DB_PASS = os.environ.get("POSTGRES_PASSWORD", "")
DB_NAME = "nexus_db"
DB_PORT = 5432


def download_postgresql():
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    if (PG_BIN / "postgres.exe").exists():
        print(f"[OK] PostgreSQL binaries already exist at {PG_BIN}")
        return

    if not ZIP_PATH.exists():
        print(f"Downloading PostgreSQL 16 binaries from {DOWNLOAD_URL}...")
        req = urllib.request.Request(DOWNLOAD_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp, open(ZIP_PATH, "wb") as out_file:
            total_size = int(resp.headers.get("Content-Length", 0))
            downloaded = 0
            chunk_size = 4 * 1024 * 1024  # 4 MB chunks
            last_pct = 0
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                out_file.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    pct = int(downloaded * 100 / total_size)
                    if pct >= last_pct + 10:
                        print(f"  Downloaded: {pct}% ({downloaded // (1024*1024)} MB / {total_size // (1024*1024)} MB)")
                        last_pct = pct
        print(f"[OK] Downloaded {ZIP_PATH.name} ({ZIP_PATH.stat().st_size // (1024*1024)} MB)")

    print(f"Extracting {ZIP_PATH.name} to {TOOLS_DIR}...")
    with zipfile.ZipFile(ZIP_PATH, "r") as zip_ref:
        zip_ref.extractall(TOOLS_DIR)
    print(f"[OK] Extracted to {PG_DIR}")


def init_database():
    if (PG_DATA / "PG_VERSION").exists():
        print(f"[OK] PostgreSQL data directory already initialized at {PG_DATA}")
        return

    initdb_exe = PG_BIN / "initdb.exe"
    print(f"Initializing database cluster with {initdb_exe}...")
    cmd = [
        str(initdb_exe),
        "-D", str(PG_DATA),
        "-U", "postgres",
        "-A", "trust",
        "-E", "UTF8",
        "--locale=C"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[ERROR] initdb failed:\n{res.stderr}")
        sys.exit(1)
    print("[OK] PostgreSQL cluster initialized successfully.")


def start_server():
    pg_ctl = PG_BIN / "pg_ctl.exe"
    status_cmd = [str(pg_ctl), "-D", str(PG_DATA), "status"]
    status_res = subprocess.run(status_cmd, capture_output=True, text=True)
    if "is running" in status_res.stdout:
        print("[OK] PostgreSQL server is already running.")
        return

    print("Starting PostgreSQL server...")
    start_cmd = [
        str(pg_ctl),
        "-D", str(PG_DATA),
        "-l", str(LOG_FILE),
        "-o", f"-p {DB_PORT}",
        "start"
    ]
    start_res = subprocess.run(start_cmd, capture_output=True, text=True)
    if start_res.returncode != 0:
        print(f"[ERROR] pg_ctl start failed:\n{start_res.stderr}\nCheck {LOG_FILE}")
        sys.exit(1)

    # Wait for server to accept connections
    for _ in range(15):
        time.sleep(1)
        check_res = subprocess.run(status_cmd, capture_output=True, text=True)
        if "is running" in check_res.stdout:
            print("[OK] PostgreSQL server started and accepting connections.")
            return
    print("[WARNING] PostgreSQL server startup check timed out; proceeding to verify via socket.")


def create_nexus_database():
    psql_exe = PG_BIN / "psql.exe"
    sql = f"""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '{DB_USER}') THEN
            CREATE ROLE {DB_USER} WITH LOGIN SUPERUSER PASSWORD '{DB_PASS}';
        ELSE
            ALTER ROLE {DB_USER} WITH PASSWORD '{DB_PASS}';
        END IF;
    END
    $$;
    SELECT '1' FROM pg_database WHERE datname = '{DB_NAME}';
    """
    check_cmd = [str(psql_exe), "-U", "postgres", "-p", str(DB_PORT), "-c", sql]
    res = subprocess.run(check_cmd, capture_output=True, text=True)
    if DB_NAME not in res.stdout:
        print(f"Creating database {DB_NAME}...")
        create_db = [str(PG_BIN / "createdb.exe"), "-U", "postgres", "-p", str(DB_PORT), "-O", DB_USER, DB_NAME]
        db_res = subprocess.run(create_db, capture_output=True, text=True)
        if db_res.returncode == 0:
            print(f"[OK] Database {DB_NAME} created with owner {DB_USER}.")
        else:
            print(f"createdb returned: {db_res.stderr}")
    else:
        print(f"[OK] Database {DB_NAME} already exists.")


def verify_connection():
    try:
        import psycopg
        conn_str = f"host=localhost port={DB_PORT} user={DB_USER} password={DB_PASS} dbname={DB_NAME}"
        with psycopg.connect(conn_str) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT version();")
                ver = cur.fetchone()[0]
                print(f"[OK] Connected via psycopg3 to live PostgreSQL:\n     {ver}")
                cur.execute("SELECT current_user, current_database();")
                user, db = cur.fetchone()
                print(f"[OK] Session User: {user}, Database: {db}")
                return True
    except Exception as e:
        print(f"[ERROR] Failed to connect via psycopg: {e}")
        return False


if __name__ == "__main__":
    download_postgresql()
    init_database()
    start_server()
    create_nexus_database()
    success = verify_connection()
    if success:
        print("\n=== POSTGRESQL SETUP COMPLETE ===")
        print(f"DATABASE_URL=postgresql+psycopg://{DB_USER}:********@localhost:{DB_PORT}/{DB_NAME}")
    else:
        sys.exit(1)
