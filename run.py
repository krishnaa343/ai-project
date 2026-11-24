import os
import sys
import time
import socket
import subprocess
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

def is_port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        return s.connect_ex((host, port)) == 0

def start_postgres_if_needed():
    if is_port_in_use(5432):
        print("[OK] PostgreSQL is already running on port 5432.")
        return None

    pg_bin = ROOT_DIR / "tools" / "pgsql" / "bin" / "postgres.exe"
    pg_data = ROOT_DIR / "tools" / "pgsql" / "data"

    if not pg_bin.exists():
        print("[WARNING] Local PostgreSQL binary not found at tools/pgsql/bin/postgres.exe.")
        return None

    print("[...] Starting local PostgreSQL daemon...")
    pg_proc = subprocess.Popen(
        [str(pg_bin), "-D", str(pg_data), "-p", "5432"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
    )

    for _ in range(15):
        time.sleep(0.5)
        if is_port_in_use(5432):
            print("[OK] PostgreSQL started successfully.")
            return pg_proc

    print("[WARNING] PostgreSQL started, waiting for port 5432...")
    return pg_proc

def main():
    print("=" * 65)
    print("           NEXUS - MULTI-AGENT BUSINESS INTELLIGENCE          ")
    print("=" * 65)

    # 1. Start PostgreSQL if not already running
    pg_proc = start_postgres_if_needed()

    # 2. Start Backend FastAPI
    print("[...] Starting FastAPI Backend on http://127.0.0.1:8000...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(ROOT_DIR)
    )

    # Wait for backend to bind port 8000
    for _ in range(20):
        time.sleep(0.5)
        if is_port_in_use(8000):
            print("[OK] Backend is live at http://127.0.0.1:8000")
            break

    # 3. Start Frontend Vite
    print("[...] Starting React Frontend on http://localhost:5173...")
    npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
    frontend_dir = ROOT_DIR / "frontend"

    frontend_proc = subprocess.Popen(
        [npm_cmd, "run", "dev"],
        cwd=str(frontend_dir)
    )

    # Wait for frontend to be ready
    for _ in range(20):
        time.sleep(0.5)
        if is_port_in_use(5173):
            print("[OK] Frontend is live at http://localhost:5173")
            break

    print("=" * 65)
    print("  NEXUS IS RUNNING!")
    print("  👉 Frontend: http://localhost:5173")
    print("  👉 Backend Docs: http://127.0.0.1:8000/docs")
    print("  Press Ctrl+C to stop all services.")
    print("=" * 65)

    # Automatically open browser
    try:
        webbrowser.open("http://localhost:5173")
    except Exception:
        pass

    try:
        while True:
            time.sleep(1)
            # If backend or frontend exited unexpectedly, terminate
            if backend_proc.poll() is not None:
                print("[ERROR] Backend terminated unexpectedly.")
                break
            if frontend_proc.poll() is not None:
                print("[ERROR] Frontend terminated unexpectedly.")
                break
    except KeyboardInterrupt:
        print("\nShutting down NEXUS services...")
    finally:
        print("Stopping frontend...")
        frontend_proc.terminate()
        print("Stopping backend...")
        backend_proc.terminate()
        if pg_proc:
            print("Stopping PostgreSQL...")
            pg_proc.terminate()
        print("Done. Goodbye!")

if __name__ == "__main__":
    main()
