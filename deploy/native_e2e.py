"""Launch the native application and exercise real HTTP, frontend assets and inference."""
from __future__ import annotations

import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import urllib.request
import json

from .smoke_test import _Client, run, wait_for_health

ROOT = Path(__file__).resolve().parent.parent


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    token = os.environ.get("AURA_AUTH_TOKEN") or secrets.token_hex(32)
    with tempfile.TemporaryDirectory(prefix="aura-native-e2e-", ignore_cleanup_errors=True) as td:
        env = dict(os.environ, AURA_AUTH_TOKEN=token, AURA_DB_PATH=str(Path(td) / "cases.db"),
                   AURA_SITE_ID="native-e2e", AURA_SKIP_BRAIN="1",
                   AURA_ALLOW_OPEN_ACCESS="0", AURA_ENABLE_DICOM_LISTENER="0",
                   MPLCONFIGDIR=str(Path(td) / "matplotlib"), OMP_NUM_THREADS="4")
        log_path = Path(td) / "server.log"
        with log_path.open("w") as log:
            popen_kwargs = {}
            if os.name == "nt":
                popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
            proc = subprocess.Popen([sys.executable, "-m", "deploy.native", "start",
                                     "--port", str(port)], cwd=ROOT, env=env,
                                    stdout=log, stderr=subprocess.STDOUT, **popen_kwargs)
            try:
                base = f"http://127.0.0.1:{port}"
                if not wait_for_health(base, 180):
                    raise RuntimeError("native server did not become healthy")
                for path in ("/", "/app", "/static/js/console.js", "/static/js/neuroview.js"):
                    with urllib.request.urlopen(base + path, timeout=10) as response:
                        assert response.status == 200 and response.read(), path
                        print(f"PASS native frontend {path} -> 200")
                client = _Client(base, token=token)
                code, body, _ = client.get("/v1/engines")
                assert code == 200
                engines = {engine["engine_id"]: engine["status"] for engine in body["engines"]}
                assert engines["thorax"] == "available" and engines["neuromind"] == "unavailable"
                print("PASS native availability: chest available, neural MRI unavailable")
                return run(client, expect_brain=False)
            except Exception:
                print(log_path.read_text(errors="replace")[-4000:], file=sys.stderr)
                raise
            finally:
                if os.name == "nt":
                    import signal
                    try:
                        proc.send_signal(signal.CTRL_BREAK_EVENT)
                    except OSError:
                        proc.terminate()
                else:
                    proc.terminate()
                try:
                    proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)


if __name__ == "__main__":
    raise SystemExit(main())
