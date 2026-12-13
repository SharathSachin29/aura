"""Native setup and localhost startup. Run from the repository root."""
from __future__ import annotations

import argparse
from importlib.metadata import version, PackageNotFoundError
import os
from pathlib import Path
import secrets
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent.parent


def require_python():
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError("The verified native lock requires Python 3.12. Use a separate AURA environment.")


def require_serving_stack():
    for package, expected in (("torch", "2.15.0"), ("torchvision", "0.29.2")):
        try:
            installed = version(package).split("+", 1)[0]
        except PackageNotFoundError as exc:
            raise RuntimeError(f"Native dependency {package} is missing; rerun setup") from exc
        if installed != expected:
            raise RuntimeError(f"Native serving requires the reviewed {package}=={expected} pin; rerun setup")


def setup(index: str):
    require_python()
    target = ROOT / ".venv"
    python = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        if target.exists():
            raise RuntimeError(".venv exists without a Python executable; preserve it and choose a clean environment")
        venv.EnvBuilder(with_pip=True).create(target)
    subprocess.run([str(python), "-c", "import sys; assert sys.version_info[:2] == (3,12)"], check=True)
    pip_net_args = ["--timeout", "120", "--retries", "10"]
    subprocess.run([str(python), "-m", "pip", "install", *pip_net_args, "--index-url",
                    f"https://download.pytorch.org/whl/{index}",
                    "torch==2.15.0", "torchvision==0.29.2"], check=True)
    subprocess.run([str(python), "-m", "pip", "install", *pip_net_args, "-r", "requirements-native.lock"],
                   cwd=ROOT, check=True)
    subprocess.run([str(python), "-m", "pip", "check"], check=True)
    print("Environment ready. Model weights are not downloaded by setup; verify authorized artifacts before starting.")


def configure_runtime(state_dir: Path | None = None):
    """Keep mutable state out of served artifacts and use attributable local auth."""
    state_dir = Path(state_dir or ROOT / ".aura-state").resolve()
    state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    cache = state_dir / "matplotlib"
    cache.mkdir(exist_ok=True, mode=0o700)
    os.environ.setdefault("MPLCONFIGDIR", str(cache))
    os.environ.setdefault("MPLBACKEND", "Agg")
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    os.environ.setdefault("AURA_DB_PATH", str(state_dir / "aura.db"))
    os.environ.setdefault("AURA_SITE_ID", "aura-local")
    os.environ.setdefault("AURA_RATE_LIMIT_RPM", "120")
    os.environ.setdefault("AURA_ALLOW_OPEN_ACCESS", "0")
    os.environ.setdefault("AURA_ENABLE_DICOM_LISTENER", "0")
    os.environ["AURA_ALLOW_FALLBACK_VISION"] = "0"
    if not os.environ.get("AURA_AUTH_TOKEN"):
        token_file = state_dir / "auth-token"
        try:
            fd = os.open(token_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd, "w") as handle:
                handle.write(secrets.token_hex(32) + "\n")
        token = token_file.read_text().strip()
        if len(token) < 32:
            raise RuntimeError("Existing local auth-token is empty or too short; preserve and replace it before startup")
        os.environ["AURA_AUTH_TOKEN"] = token
        print(f"Sign in with your name and the token in {token_file}. The token is not printed in logs.")
    return state_dir


def start(port: int, check_only: bool):
    require_python()
    if not 1 <= port <= 65535:
        raise RuntimeError("Port must be between 1 and 65535")
    configure_runtime()
    require_serving_stack()
    # Existing complete deployments may opt into full model preflight explicitly.
    if "AURA_SKIP_BRAIN" not in os.environ:
        os.environ["AURA_SKIP_BRAIN"] = "0" if (
            ROOT / "aura/artifacts/brain/checkpoints/best_brain_model.pt").is_file() else "1"
    if os.environ["AURA_SKIP_BRAIN"] == "1":
        print("Brain MRI neural inference unavailable; chest-only research operation.")
    subprocess.run([sys.executable, "-m", "pip", "check"], check=True)
    subprocess.run([sys.executable, "-m", "deploy.preflight"], cwd=ROOT, check=True)
    if check_only:
        return
    print(f"AURA research interface: http://127.0.0.1:{port}", flush=True)
    # The existing FastAPI app serves the HTML/JS frontend. No second server is needed.
    import uvicorn
    uvicorn.run("aura.gateway.app:app", host="127.0.0.1", port=port, workers=1,
                log_level=os.environ.get("AURA_LOG_LEVEL", "info"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("setup")
    install.add_argument("--torch-index", choices=("cpu", "cu132"), default="cpu")
    run = commands.add_parser("start")
    run.add_argument("--port", type=int, default=int(os.environ.get("AURA_PORT", "8000")))
    run.add_argument("--check", action="store_true")
    args = parser.parse_args()
    os.chdir(ROOT)
    try:
        setup(args.torch_index) if args.command == "setup" else start(args.port, args.check)
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"AURA startup/setup failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
