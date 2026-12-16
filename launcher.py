"""Local development launcher for Katalyse 0.3.0 (Python 3.11+)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import urllib.parse
import venv
import webbrowser

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"


def python_environment(force: bool) -> Path:
    executable = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not executable.is_file():
        print("Creating .venv ...", flush=True)
        venv.EnvBuilder(with_pip=True).create(VENV)
    subprocess.run(
        [str(executable), "-c", "import sys; assert sys.version_info >= (3, 11)"],
        check=True,
    )
    fingerprint = hashlib.sha256((ROOT / "pyproject.toml").read_bytes()).hexdigest()
    marker = VENV / ".katalyse-install"
    if force or not marker.is_file() or marker.read_text().strip() != fingerprint:
        print("Installing Katalyse dependencies ...", flush=True)
        subprocess.run([str(executable), "-m", "pip", "install", "-e", "."], check=True)
        marker.write_text(fingerprint + "\n")
    return executable


def check_port(port: int) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as exc:
            raise RuntimeError(f"Port {port} unavailable; stop the existing server or use --port.") from exc


def stop(process: subprocess.Popen | None) -> None:
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def wait_for_api(process: subprocess.Popen, url: str) -> None:
    deadline = time.monotonic() + 90
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"API exited with code {process.returncode}.")
        try:
            with opener.open(url + "/healthz", timeout=1) as response:
                data = json.load(response)
                if data.get("status") == "ok" and data.get("mode") == "demo":
                    if process.poll() is None:
                        return
        except (OSError, ValueError):
            pass
        time.sleep(0.35)
    raise RuntimeError("The API did not become ready within 90 seconds.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Start the local Katalyse demo and worker.")
    parser.add_argument("--port", default=8000, type=int)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--install", action="store_true", help="Reinstall project dependencies")
    args = parser.parse_args()
    api = worker = None
    try:
        os.chdir(ROOT)
        if sys.version_info < (3, 11):
            raise RuntimeError("Python 3.11+ is required (3.12 recommended).")
        if not (ROOT / "backend/katalyse/api.py").is_file() or not (ROOT / "pyproject.toml").is_file():
            raise RuntimeError("Place launcher.py at the root of the Katalyse repository.")
        if not 1 <= args.port <= 65535:
            raise RuntimeError("Port must be between 1 and 65535.")
        check_port(args.port)
        executable = python_environment(args.install)
        env = os.environ.copy()
        env["KATALYSE_MODE"] = "demo"
        # This launcher deliberately keeps demo data on the local SQLite file.
        db = "sqlite:///./katalyse-v02.db"
        if env.get("KATALYSE_DATABASE_URL") not in (None, "", db):
            raise RuntimeError("A custom database URL is set. Use the existing startup scripts or unset it for this local demo.")
        env["KATALYSE_DATABASE_URL"] = db
        env["KATALYSE_ALLOW_PUBLIC_SEARCH"] = "0"
        env["PYTHONPATH"] = str(ROOT / "backend")
        for key in ("KATALYSE_DEMO_TOKEN", "KATALYSE_REVIEWER_TOKEN", "KATALYSE_CURSOR_SECRET"):
            if not env.get(key):
                env[key] = secrets.token_urlsafe(32)
        url = f"http://127.0.0.1:{args.port}"
        print(f"\nKatalyse | Local demo\n{url}", flush=True)
        print(f"Researcher token: {env['KATALYSE_DEMO_TOKEN']}", flush=True)
        print(f"Reviewer token:   {env['KATALYSE_REVIEWER_TOKEN']}\n", flush=True)
        # Start the API first so database schema initialization has completed
        # before the separate worker opens the same database.
        api = subprocess.Popen([str(executable), "-m", "uvicorn", "katalyse.api:app",
                                "--host", "127.0.0.1", "--port", str(args.port)], env=env)
        wait_for_api(api, url)
        worker = subprocess.Popen([str(executable), "-m", "katalyse.worker"], env=env)
        time.sleep(0.5)
        if worker.poll() is not None:
            raise RuntimeError(f"Worker exited with code {worker.returncode}.")
        print("API ready. Worker started. Press Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(url + "#katalyse-local=" + urllib.parse.quote(env["KATALYSE_DEMO_TOKEN"], safe=""))
        while api.poll() is None and worker.poll() is None:
            time.sleep(0.5)
        raise RuntimeError(f"A service stopped (API={api.poll()}, worker={worker.poll()}).")
    except KeyboardInterrupt:
        print("\nStopping Katalyse ...", flush=True)
        return 0
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"\nError: {exc}", file=sys.stderr, flush=True)
        return 1
    finally:
        stop(worker)
        stop(api)


if __name__ == "__main__":
    sys.exit(main())

