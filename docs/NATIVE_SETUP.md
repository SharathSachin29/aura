# Native AURA setup

AURA is a research prototype. The gateway serves the existing HTML/JavaScript interface; no separate frontend server is needed. The verified lock targets Python 3.12 with PyTorch `2.15.0` and torchvision `0.29.2`. Windows CPU setup and localhost operation (`Python 3.12.10`, `.venv`, `setup_windows.bat`, `start_aura.bat`) are verified; Ubuntu/WSL script syntax (`bash -n`) passed, while a WSL `.venv` install and RTX `cu132` runtime validation remain unverified.

## Windows

Install Python 3.12 with the Python Launcher and Git with Git LFS. Clone the repository, enter its root and run `git lfs install` followed by `git lfs pull` for artifacts you are authorized to access. Run `setup_windows.bat` (from paths with spaces/parentheses is supported; `deploy/native.py` passes `--timeout 120 --retries 10` for slower connections), then double-click `start_aura.bat` (set `AURA_NO_PAUSE=1` in automated scripts to suppress interactive `pause` on error). These scripts use an isolated `.venv`; they do not alter another project's ML environment.

Default setup selects CPU wheels (`torch 2.15.0+cpu`). For the optional NVIDIA build use `setup_windows.bat --torch-index cu132`. Although `NVIDIA GeForce RTX 3050 6GB Laptop GPU` (`Driver 610.91`, `CUDA UMD 13.3`) was detected, `cu132` runtime execution has not been executed here. Setting `AURA_DEVICE=cpu` forces CPU execution across chest, brain-serving, and MIMIC pipelines. Do not replace drivers automatically.

## Ubuntu / WSL

Use Python 3.12 with its venv package, Git and Git LFS. From the repository root:

```bash
git lfs install
git lfs pull
bash setup_ubuntu.sh
bash start_aura.sh
```

`AURA_SETUP_PYTHON` may select a Python 3.12 interpreter. Setup installs official PyTorch wheels, the pinned native dependency lock and checks dependency consistency. It does not fetch restricted datasets or external brain exports. Existing incomplete environments are reported rather than deleted. Setup requires network access to package indexes.

## Startup, state and authentication

Open `http://127.0.0.1:8000/app`; the landing page is `/`. Pass `--port 8001` to either start script to change the port. Use `--check` to perform dependency/model preflight without starting the server.

The launcher binds HTTP to localhost, disables the optional DICOM listener, refuses heuristic chest fallback and checks genuine model artifacts. It places the database, writable Matplotlib cache and local token under `.aura-state/`, which is gitignored. It generates a persistent private token when `AURA_AUTH_TOKEN` is not provided; sign in with your name and the value in `.aura-state/auth-token`. Do not share or commit that file. POSIX creation modes are restricted; on Windows keep the project under your private user profile and verify its ACL. The token is never printed in startup logs.

The launcher defaults to a local site identity and 120 requests/minute per principal. Environment variables set by the operator override these defaults. `.env.example` is a reference: variables must be set in the shell; it is not automatically evaluated. Keep the service local until an authorized deployment review covers TLS, accounts, network boundaries and data governance. If explicitly enabled, the mock DICOM listener also binds localhost.

## Models and integrity

`aura/artifacts/model_manifest.json` records existing integrity pins and unresolved provenance/redistribution status. Expected brain hashes are unchanged. Integrity does not establish licensing or clinical quality. Do not distribute weights, embeddings, sample images or derived patient data merely because source code uses an open software license.

The chest model is loaded strictly from `aura/artifacts/best_model.pt`; serving does not request ImageNet weights. The change was checked against the original serving path: all 727 state entries and fixed-sample logits were exactly equal on CPU. This is a regression check, not an accuracy study or a statistical performance benchmark.

Without the validated external brain checkpoint, the API reports NeuroMind as unavailable and refuses resolution. A matching hash is followed by safe structure, architecture and state-dict validation on CPU before availability is advertised. Full MRI segmentation remains unavailable in a fresh checkout. Auxiliary MRI embeddings do not restore that capability. Once approved exports exist, use `python deploy/fetch_models.py --from-local /authorized/model_export`; do not bypass a hash mismatch.

## Verification

```bash
.venv/bin/python -m pip check
.venv/bin/python -m deploy.preflight --skip-brain
.venv/bin/python -m pytest -vv -m 'not slow' --durations=20 -o faulthandler_timeout=120
.venv/bin/python -m unittest discover -s deploy/tests -v
node --test deploy/tests/test_neuroview_security.cjs
.venv/bin/python -m deploy.smoke_test
```

On Windows use `.venv\Scripts\python.exe` instead of `.venv/bin/python`. For authenticated smoke testing set a temporary `AURA_AUTH_TOKEN` in that process's environment. Against a running server use the server's token and `--url http://127.0.0.1:8000`; in-process smoke uses a temporary database by default. Node is needed only for frontend regression tests, not application execution.

`fetch_models.py --verify-only` checks the full model bundle and intentionally fails when brain exports are absent. `preflight --skip-brain` is the chest-only check. No setup/start command trains models, rewrites calibration, downloads datasets or publishes artifacts.

## Research limits

Software tests do not establish clinical validity. The full MRI models, Windows startup, GPU performance, external clinical evaluation and current redistribution rights still need their respective evidence. Optional quantum providers and MRI visualization dependencies may require additional authorized network resources. Do not infer quantum advantage from the existence of circuit code.
