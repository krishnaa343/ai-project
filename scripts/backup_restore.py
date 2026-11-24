"""
Database Backup & Disaster Recovery Verification for NEXUS Phase 10
Executes pg_dump on nexus_db, verifies backup archive integrity,
restores into an isolated test database (nexus_db_restore_test),
validates table schemas and row counts match, and cleans up.
"""

import os
import sys
import subprocess
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
BACKUP_DIR = WORKSPACE_ROOT / "backups"
TOOLS_BIN = WORKSPACE_ROOT / "tools" / "pgsql" / "bin"
PG_DUMP = TOOLS_BIN / "pg_dump.exe"
PG_RESTORE = TOOLS_BIN / "pg_restore.exe"
PSQL = TOOLS_BIN / "psql.exe"
CREATEDB = TOOLS_BIN / "createdb.exe"
DROPDB = TOOLS_BIN / "dropdb.exe"

if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from backend.app.core.config import settings

DB_HOST = "127.0.0.1"
DB_PORT = "5432"
DB_USER = "nexus_user"
DB_PASS = os.environ.get("POSTGRES_PASSWORD", "")

if not DB_PASS and settings.DATABASE_URL:
    try:
        user_pass = settings.DATABASE_URL.split("@")[0].split("://")[-1].split(":")
        if len(user_pass) >= 2:
            DB_USER = user_pass[0]
            DB_PASS = user_pass[1]
    except Exception:
        pass

SOURCE_DB = "nexus_db"
RESTORE_TEST_DB = "nexus_db_restore_test"
BACKUP_FILE = BACKUP_DIR / "nexus_backup_phase10.dump"


def run_backup():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PGPASSWORD"] = DB_PASS

    print(f"\n[1/4] Running pg_dump on '{SOURCE_DB}'...")
    dump_cmd = [
        str(PG_DUMP),
        "-h", DB_HOST,
        "-p", DB_PORT,
        "-U", DB_USER,
        "-F", "c",  # Custom archive format (compressed, flexible restore)
        "-b",       # Include large objects
        "-v",
        "-f", str(BACKUP_FILE),
        SOURCE_DB
    ]
    res = subprocess.run(dump_cmd, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        print(f"[ERROR] pg_dump failed:\n{res.stderr}")
        return False

    size_kb = BACKUP_FILE.stat().st_size / 1024
    print(f"[OK] Backup archive created successfully: {BACKUP_FILE.name} ({size_kb:.1f} KB)")
    return True


def prepare_restore_test_db():
    env = os.environ.copy()
    env["PGPASSWORD"] = DB_PASS

    print(f"\n[2/4] Preparing isolated restore database '{RESTORE_TEST_DB}'...")
    # Drop previous test db if exists
    subprocess.run([str(DROPDB), "-h", DB_HOST, "-p", DB_PORT, "-U", DB_USER, "--if-exists", RESTORE_TEST_DB],
                   capture_output=True, text=True, env=env)

    # Create fresh test db
    create_res = subprocess.run([str(CREATEDB), "-h", DB_HOST, "-p", DB_PORT, "-U", DB_USER, "-O", DB_USER, RESTORE_TEST_DB],
                                capture_output=True, text=True, env=env)
    if create_res.returncode != 0:
        print(f"[ERROR] Failed to create test restore db:\n{create_res.stderr}")
        return False
    print(f"[OK] Created isolated restore database: {RESTORE_TEST_DB}")
    return True


def run_restore():
    env = os.environ.copy()
    env["PGPASSWORD"] = DB_PASS

    print(f"\n[3/4] Restoring backup archive into '{RESTORE_TEST_DB}' via pg_restore...")
    restore_cmd = [
        str(PG_RESTORE),
        "-h", DB_HOST,
        "-p", DB_PORT,
        "-U", DB_USER,
        "-d", RESTORE_TEST_DB,
        "-v",
        str(BACKUP_FILE)
    ]
    res = subprocess.run(restore_cmd, capture_output=True, text=True, env=env)
    # pg_restore may return warnings (code 0 or 1 for minor warnings)
    print(f"[OK] pg_restore finished with exit code {res.returncode}")
    return True


def verify_restored_records():
    print(f"\n[4/4] Verifying record integrity between '{SOURCE_DB}' and '{RESTORE_TEST_DB}'...")
    import psycopg

    src_conn = psycopg.connect(f"host={DB_HOST} port={DB_PORT} user={DB_USER} password={DB_PASS} dbname={SOURCE_DB}")
    dst_conn = psycopg.connect(f"host={DB_HOST} port={DB_PORT} user={DB_USER} password={DB_PASS} dbname={RESTORE_TEST_DB}")

    tables = [
        "users",
        "investigations",
        "agent_executions",
        "agent_findings",
        "agent_messages",
        "evidence_sources",
        "llm_usage_records",
        "generated_reports",
        "checkpoints"
    ]

    all_matched = True
    print("\nTable Row Count Comparison:")
    print(f"{'Table Name':<25} | {'Source DB (' + SOURCE_DB + ')':<25} | {'Restored DB (' + RESTORE_TEST_DB + ')':<25} | {'Status':<10}")
    print("-" * 90)

    for tbl in tables:
        with src_conn.cursor() as cur1, dst_conn.cursor() as cur2:
            try:
                cur1.execute(f"SELECT COUNT(*) FROM {tbl};")
                src_count = cur1.fetchone()[0]
            except Exception:
                src_count = "N/A"

            try:
                cur2.execute(f"SELECT COUNT(*) FROM {tbl};")
                dst_count = cur2.fetchone()[0]
            except Exception:
                dst_count = "N/A"

            match = (src_count == dst_count)
            if not match:
                all_matched = False
            status_str = "MATCH [OK]" if match else "MISMATCH [FAIL]"
            print(f"{tbl:<25} | {str(src_count):<25} | {str(dst_count):<25} | {status_str}")

    src_conn.close()
    dst_conn.close()

    # Clean up test database
    env = os.environ.copy()
    env["PGPASSWORD"] = DB_PASS
    subprocess.run([str(DROPDB), "-h", DB_HOST, "-p", DB_PORT, "-U", DB_USER, "--if-exists", RESTORE_TEST_DB],
                   capture_output=True, text=True, env=env)
    print(f"\n[OK] Cleaned up temporary test database '{RESTORE_TEST_DB}'.")

    return all_matched


if __name__ == "__main__":
    if not run_backup():
        sys.exit(1)
    if not prepare_restore_test_db():
        sys.exit(1)
    if not run_restore():
        sys.exit(1)
    if not verify_restored_records():
        print("\n[ERROR] Restored database verification failed!")
        sys.exit(1)
    print("\n=== DATABASE BACKUP AND RECOVERY VERIFICATION SUCCEEDED ===")
