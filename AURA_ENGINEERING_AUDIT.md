# AURA engineering audit — native recovery

Date: 2026-12-10. Base: `cdbd6613cb4268a8f82472e79b8313edc05ada05`.
Implementation commit: `43d05d5b47ae6a3c3c0c1bac99497524974569d2`.
Working branch: `fix/aura-native-recovery`.

## Executive summary

A restricted, native Linux chest-only research milestone is verified. Native setup, preflight, frontend asset serving, authentication and genuine chest inference passed. Full neural brain MRI remains unavailable, Windows/CUDA execution is unverified, and hosted GitHub delivery is blocked. This is not complete multimodal or clinical validation.

Docker has been removed from the working branch, including its workflow, publication configuration and dedicated documentation. The remote repository has not been updated: GitHub branch creation still returns HTTP 403, “Resource not accessible by integration.” No PR or hosted CI success is claimed.

Final delivery stack: Python 3.12.16, torch 2.15.0+cpu, torchvision 0.29.2+cpu, NumPy 2.2.6, Pillow 13.0.0, filelock 4.4.2 and setuptools 84.2.1. The native lock pins 81 dependencies. Setup supports a separately selected official cu132 wheel index, but no NVIDIA device was available here to validate it.

## Initial state and access

The preceding audit had only partial source, six passing transport fixtures, failed Docker smoke, cancelled normal CI and no executed model inference. This recovery obtained the complete repository snapshot and four existing LFS artifacts. Source/blob identity was checked against the pinned Git tree; a historical document with invalid UTF-8 bytes was restored byte-for-byte against its original blob hash and left unchanged.

The workspace is remote Linux, with approximately 9.7 GiB RAM and a 20 GiB scratch disk. It is not the user's Ryzen/RTX laptop. No Windows project folder or WSL backup mount exists here. Installing packages and running native CPU tests was possible; Windows/CUDA validation was not.

GitHub read access succeeded; write access failed before creating a remote branch. Local main and original model bytes were preserved. Changes are isolated on the local development branch. Original removed configurations remain recoverable from the base commit.

## Implemented changes

- Replaced active deployment with native setup/start scripts for Windows and Ubuntu and a shared Python launcher. The existing FastAPI app serves the frontend; no UI framework replacement was introduced.
- Added a reviewed Python 3.12 dependency lock, official torch wheel selection, dependency checks and an exact reviewed torch/torchvision startup guard. Native startup never initiates training.
- Kept mutable DB/cache/token state under private, ignored `.aura-state/`. The launcher binds HTTP to localhost, generates a private token when needed, sets site/rate-limit defaults and disables heuristic chest fallback.
- Made the mock DICOM listener opt-in and localhost-bound.
- Preserved model fetching, checksums, preflight, health routes, authentication and smoke checks. Added real native-server HTTP/asset/inference integration.
- Removed automatic unsafe unpickling from both brain serving-loader paths, including architecture metadata. Checkpoint dictionaries and named tensor states are validated; strict key/shape compatibility remains enforced.
- Added hash-plus-actual-model-load gating before advertising MRI availability. Missing, corrupt or incompatible brain weights report unavailable; registry resolution refuses them and the console displays the unavailable state.
- Replaced dynamic NeuroView error/label/count HTML interpolation with DOM text construction.
- Disabled inherited proxy routing for the local copilot client, preventing local prompts from being routed through environmental HTTP/SOCKS proxies.
- Removed unnecessary ImageNet initialization from serving and diagnostic loading while preserving training initialization defaults.
- Streamed Score-CAM masks with smaller batches; all channels remain enabled by default. Added batch-invariance and hook-cleanup checks.
- Fixed quantum reference-cache keys to include circuit structure and bounded the cache. Recycled object IDs can no longer reuse a product-state baseline for a ring circuit.
- Replaced normal CI with native setup, model preflight, full non-slow tests, DOM/transport regression checks, native HTTP integration, verbose reporting, faulthandler diagnostics and a separate OSV advisory job. Verified Node 24 action runtimes from upstream action metadata.
- Updated setup, provenance, security, readiness and recovery documentation. Historical scientific/audit records remain labelled historical rather than having their findings rewritten.

## Removed files and removal verification

| Removed path | Native functionality preserved |
|---|---|
| Dockerfile | dependency setup, preflight and safe startup |
| .dockerignore | private state remains ignored by Git; redistribution requires separate review |
| docker-compose.yml | native HTTP/SQLite runtime; an external native PostgreSQL service can be configured separately |
| .github/workflows/docker.yml | native CI and HTTP integration; automatic image/GHCR publication removed |
| deploy/entrypoint.sh | shared native launcher and Windows/Ubuntu wrappers |
| docs/DOCKER_DEPLOYMENT.md | NATIVE_SETUP.md and restricted native operation instructions |
| requirements-docker.txt | every required package migrated into native requirements/lock |
| requirements-docker.lock | regenerated native lock from the reviewed environment |

All eight paths are absent. Operational workflows, dependency files, launcher scripts, README and native setup instructions contain no Docker/GHCR commands or requirements. Historical audit/manuscript mentions are records, not active installation paths. No native functionality depends on the removed files.

## Root causes and failures resolved

| Finding | Evidence and resolution |
|---|---|
| Bridged unauthenticated smoke failure | Superseded by native operation. Authentication is retained; native authenticated and rejection checks pass. |
| Unnecessary runtime network dependency | The production constructor requested ImageNet weights before strictly replacing them. Serving now initializes without external weights; all 727 loaded entries and fixed-sample logits matched the legacy initialization exactly on the reviewed stack. |
| Unsafe brain serving reads | Both the metadata reader and network reader could use executable pickle. Both now use restricted loading; executable-object fixtures fail without creating their marker. |
| False MRI availability | Registration declared availability before neural validation. Hash and actual compatibility loading now gate that claim. |
| Test failure from component exports | Standalone exports legitimately use state_dict/decoder-specific state fields. Validation now accepts the documented tensor-only component formats without restoring unsafe fallback. |
| Malformed-input tests masked by missing weights | Sequence tests explicitly bind a sentinel model, so malformed data must reach and fail real preprocessing. The sentinel cannot return inference. Separate missing/corrupt-weight tests verify unavailable behavior. |
| Local copilot failures/proxy exposure | Six tests failed because httpx inherited a SOCKS proxy without socksio. Local requests now use trust_env=False; targeted and full regressions pass. |
| Quantum baseline misattribution | Full-suite failure showed zero product-state baseline reused for a ring circuit. Object IDs were recyclable and the key omitted entangler structure. A structural key and deterministic collision regression fix this. |
| Expensive explanation test | Faulthandler identified test_gradient_methods_on_backbone[True] inside real DenseNet Score-CAM. The initial broad run measured 89.32 s there. Streaming reduces memory without dropping default channels. |
| Dependency loader advisories | The temporary torch 2.5.1 pin was rejected during review. Delivery uses 2.15.0 / torchvision 0.29.2. Initial 0.29.0 resolution correctly failed because that wheel requires torch 2.14.0; no dependency checks were bypassed. |
| Additional dependency advisories | OSV flagged filelock, Pillow and setuptools; updated to 4.4.2, 13.0.0 and 84.2.1. Final OSV scan has zero known vulnerability records across all 81 dependencies, with no unscanned dependencies or ignored findings. |
| First live HTTP probe | A probe in a separate execution namespace could not reach another session's loopback server. A co-located server/client harness then verified genuine HTTP operation. This was an environment boundary, not a gateway repair. |

The old cancelled GitHub run did not expose its exact stalled test. The locally observed expensive Score-CAM path and thread/resource controls are evidence for a performance investigation, not proof of the historical run's precise cause. No timeout was increased to hide it, and no meaningful test was removed.

## Executed validation

| Command/check | Final outcome |
|---|---|
| Native Ubuntu setup script against reviewed lock | PASS; existing environment reused safely; pip check passed |
| Native startup --check | PASS; expected missing-brain and licensing warnings |
| pytest -vv -m "not slow" --durations=20 -o faulthandler_timeout=120 | **888 passed, 50 skipped, 4 deselected; 251.70 s; zero failures/errors** |
| unittest discover -s deploy/tests -v | 6 HTTP transport fixtures passed |
| node --test deploy/tests/test_neuroview_security.cjs | 2 DOM security fixtures passed |
| Node syntax checks | All 8 frontend JavaScript sources passed |
| compileall on deployment and changed backend/model sources | PASS |
| Native authenticated in-process smoke | 21 checks passed |
| python -m deploy.native_e2e | 4 real frontend asset checks, explicit chest/MRI status check and 21 authenticated HTTP/inference checks passed |
| Model initialization equivalence | 727 parameter/buffer entries and fixed-sample logits exactly equal on torch 2.15.0+cpu |
| git lfs fsck | PASS for the four original LFS artifacts |
| Model artifact diff/credential-pattern scan | No changed model/image/database binaries; no matching added credential patterns |
| Workflow YAML and every shell run block | PASS |
| bash -n on Ubuntu setup/start scripts | PASS |
| OSV pip-audit of the complete pinned lock | 81 dependency records, zero known vulnerabilities, zero unscanned records |
| Hosted GitHub Actions | NOT RUN: no remote write access |
| Windows batch scripts | Created with CRLF; execution NOT VERIFIED |
| GPU, real recovered MRI, prospective clinical evaluation | NOT VERIFIED / unavailable |

The first completed broad run had 11 failures, 874 passes and 50 skips. Those failures were addressed, not deleted. A preliminary green run used the temporary older torch stack; the table above records the reviewed delivery environment after advisory remediation. Intermediate runs interrupted for dependency upgrades are not counted as successful runs.

The 50 skips concern unavailable external corpora/artifacts/services or optional packages; four existing slow-marked corpus tests remain deselected. No new skip was introduced. The final run also reported 2,140 warnings, predominantly existing pydicom fixture deprecations, TestClient/httpx compatibility deprecation and fixture data-value warnings. Passing software tests do not measure clinical performance.

The PyPI advisory endpoint initially returned HTTP 503. The OSV fallback completed. Exact package/advisory results are saved in docs/DEPENDENCY_AUDIT.json; this is a point-in-time known-advisory check, not a security certification. The lock is version-pinned, not fully wheel-hash-locked.

## Model recovery and provenance

The chest checkpoint remains SHA-256 `6af40ad4eefbe4ef2fdf7399b911c4d8983ec6177eea695f81cb283189a5b4aa`. Real inference used the repository's research sample. No trained weights, calibration thresholds, abstention policies or clinical metrics were changed.

GitHub reported one branch (main), no releases and empty path-specific commit histories for all four required brain checkpoint destinations. The expected hashes in deploy/fetch_models.py are unchanged and recorded in the new model manifest. Windows backup binaries are inaccessible; historical tensor comparison and exact recovery therefore remain blocked. These searches do not rule out differently named exports or external storage.

No historical model was promoted solely because it could load; no expensive training was started. Full MRI segmentation remains explicitly unavailable. Existing embeddings and the sequence classifier are not substitutes for a validated neural model. See MODEL_RECOVERY.md for the recovery boundary and next required evidence.

Dataset and derived-weight redistribution rights remain unresolved. The repository's prior provenance records were retained and were not treated as legal clearance. No weights, patient datasets or container images were newly published.

## Feature status

| Feature | Evidence-based status |
|---|---|
| Chest DenseNet inference | Implemented and verified on repository research sample; clinical accuracy unmeasured here |
| Classical fusion | Verified through trained native HTTP inference |
| Quantum circuits/fusion | Implemented, simulator/unit-tested; no new matched clinical comparison or hardware execution |
| Calibration, uncertainty, OOD and abstention | Existing implementation and regression tests exercised; new external clinical validation pending |
| Grad-CAM/Score-CAM | Real-backbone integration tests pass; no clinician localization assessment |
| Full neural brain segmentation | Unavailable without validated external weights |
| MRI input validation/availability | Software tests verified; synthetic fixtures are not clinical MRI evidence |
| Backend/auth/storage | Broad regression and real HTTP checks pass |
| Frontend | Real HTTP assets and targeted DOM behavior verified; full interactive/visual/accessibility review pending |
| Windows/CUDA deployment | Scripts/configuration prepared; target-machine execution pending |

## Performance

See PERFORMANCE_NATIVE.md for the single paired CPU benchmark on the final stack. It uses the same trained checkpoint, image, 16 selected activation channels and four threads in separate processes. It does not estimate clinical accuracy, GPU performance or full-channel speed. Default full-channel Score-CAM remains covered by the integration suite.

No general startup/inference speedup is claimed from a single timing sample. The runtime ImageNet download was eliminated and model equivalence was established separately.

## Before/after review scores

These are conservative engineering-review judgments, not institutional grades or clinical certification.

| Category | Before /10 | After /10 | Evidence and limit |
|---|---:|---:|---|
| AI/ML implementation | 5 | 7 | Real chest/fusion/explainability executed; full MRI missing |
| Research methodology | 4 | 4 | No new labelled cohort, leakage audit or clinical accuracy study |
| Model reliability | 2 | 6 | Integrity, strict loading, state equality and explicit refusal; no MRI validation |
| Backend engineering | 5 | 7 | Broad auth/storage tests and actual HTTP pipeline; production load not assessed |
| Frontend engineering | 4 | 6 | DOM injection addressed and assets served; visual/accessibility review pending |
| Security | 3 | 7 | Restricted loaders, patched pins, zero known-advisory scan, proxy/localhost defaults; no independent penetration test |
| DevOps/MLOps | 3 | 6 | Native lock/setup and CI implementation; hosted CI and Windows/CUDA pending |
| Testing/reproducibility | 3 | 8 | 888 tests plus transport, DOM and genuine HTTP; external-data skips remain |
| Documentation | 6 | 7 | Native setup, security/provenance and current evidence recorded |
| Research prototype readiness | 2 | 5 | Verified restricted chest-only milestone; multimodal/clinical completion blocked |
| Mean | 3.7 | 6.3 | Readiness is not implied by the mean score |

## Delivery status and remaining blockers (updated 2026-12-13 on Windows target laptop)

On 2026-12-11 through 2026-12-13, the native recovery patch (`c5c106a`, `9d9b537`) was applied cleanly to `fix/aura-native-recovery` in the real Windows checkout (`C:\Users\SHARATH SACHIN S\Downloads\aura-main (5)\aura-main`), and additional Windows, security, archive, device-selection, and frontend defects were identified, fixed, and verified locally:

### Additional fixes implemented on `fix/aura-native-recovery`
1. **Serving pickle guard & clean SQLite shutdown (`aura/gateway/app.py`):** Replaced `torch.load(..., weights_only=False)` in `/v1/model-card` with `weights_only=True`; added `store.engine.dispose()` to FastAPI lifespan shutdown so SQLite file locks release cleanly on Windows.
2. **ZIP archive traversal & zip-bomb guards (`aura/backend/foundation/mri/io/archive.py`, `neuro/engine.py`, `intake_manager.py`, `adapters/neuro.py`, `router/detector.py`):** Replaced all 4 raw `zipfile.extractall()` calls and unbounded `zf.read()` with `safe_extract_zip`, `inspect_zip_entries`, and `safe_extract_first_file` (enforcing `..` traversal rejection, symlink rejection, max file count, and streamed uncompressed size caps).
3. **Gzip decompression bounds (`aura/gateway/security.py`):** Replaced unbounded `gzip.decompress` in `parse_nifti_header` and `validate_mri_content` with `_decompress_gzip_bounded`.
4. **Device override (`AURA_DEVICE`) consistency (`aura/backend/vision/brain/inference.py`, `cli.py`, `aura/mimic/{performance,training}.py`):** Honored `AURA_DEVICE` before auto-CUDA fallback.
5. **Frontend DOM injection hardening (`aura/apps/web/js/{fx,console,history,quantum}.js` + `deploy/tests/test_neuroview_security.cjs`):** Fixed `fx.toast` (`textContent`), sanitized dynamic fields via `esc()` or `textContent`/DOM creation in `console.js` (chat `appendMsg`, upload rejection/safety lines, audit log table, sequential agent panel, worklist/longitudinal cards, removed undefined `parseMarkdown` call), `history.js`, and `quantum.js` error banner.
6. **Windows launcher & e2e reliability (`deploy/native.py`, `setup_windows.bat`, `start_aura.bat`, `deploy/preflight.py`, `deploy/native_e2e.py`):** Added `--timeout 120 --retries 10` for slower network wheel downloads, `if not defined AURA_NO_PAUSE pause` for automated/non-interactive batch invocation, removed leftover `--build-arg` preflight hint, and fixed Windows `CTRL_BREAK_EVENT` shutdown + `ignore_cleanup_errors=True` in `native_e2e.py`.

### Windows laptop verification executed (Python `3.12.10`, `torch 2.15.0+cpu`, `torchvision 0.29.2+cpu`)
- **Hardware observed:** `AMD Ryzen 5`, `15.23 GiB` RAM, `NVIDIA GeForce RTX 3050 6GB Laptop GPU` (`Driver 610.91`, `CUDA UMD 13.3` visible in both Windows and WSL `nvidia-smi`). Executed on CPU (`AURA_DEVICE=cpu`, `OMP_NUM_THREADS=4`); `cu132` GPU PyTorch runtime execution was not installed/verified.
- **`cmd /c setup_windows.bat` (path with spaces/parentheses):** PASS (`exit 0`), created isolated `.venv`, installed `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`, and all 81 packages in `requirements-native.lock`; `pip check` PASS.
- **`git lfs fsck` / `deploy/fetch_models.py --verify-only`:** `git lfs fsck` OK; `best_model.pt` OK (`28.4 MB`), 4 missing external BraTS checkpoints reported as expected (`exit 1`).
- **`python -m deploy.preflight --skip-brain` / `cmd /c start_aura.bat --check`:** PASS (`exit 0`); strict `deploy.preflight` without `--skip-brain` fails closed as intended.
- **`python -m pytest -vv -m "not slow" --durations=20 -o faulthandler_timeout=120`:** **891 passed, 50 skipped, 4 deselected** in `445.08 s` (`exit 0`).
- **`python -m unittest discover -s deploy/tests -v` & `node --test deploy/tests/test_neuroview_security.cjs` & `node --check aura/apps/web/js/*.js`:** 6 transport fixtures PASS; 4 Node DOM security tests PASS; all 8 `.js` files PASS syntax check.
- **`deploy.smoke_test` & `deploy.native_e2e` (authenticated):** 21/21 smoke checks PASS (`exit 0`); live localhost HTTP (`/` `/app` `console.js` `neuroview.js` -> `200`, `thorax=available`, `neuromind=unavailable`, `sample.jpg` upload `21.5 s`, auth `401`/`200`, clean shutdown) PASS (`exit 0`).
- **Live `start_aura.bat --port 8017` interactive session check:** Pre-restart browser session verified `/app` HTTP `200`, sign-in (`POST /v1/auth/session -> 200`), header chips (`fusion classical`, `worklist 0`, `status trained`, `brain MRI: unavailable`). Live authenticated cookie-jar HTTP verified `sample.jpg` upload (`23.546 s`, `CASE-UPLOAD-1`, `heart_failure` `0.8348`, `7` findings, explanation + report persisted in `.aura-state/aura.db`), invalid `.txt` (`415`) and fake `.nii` (`422`) refusals, and clean port `8017` release on shutdown. (Post-restart headless browser click automation on `/history`, `/quantum`, mobile viewport was blocked because the IDE Hub window was detached.)
- **`reproduce_paper.py`:** Steps 1–4 passed (input provenance, Figure 1, Figure 2, 31 drift tests); Step 5 failed on pre-existing `results/revision_r4/manifest.json` hash mismatch (left untouched).
- **WSL Ubuntu script syntax (`bash -n setup_ubuntu.sh start_aura.sh`):** PASS (`BASH_SYNTAX_OK`); WSL `.venv` execution remains pending (system Python `3.14.4`, `uv` installed).
- **Historical brain backups inspected safely (`weights_only=True`):** `Desktop\rit\presented\AURA-main\aura\artifacts\brain\checkpoints\` & `C:\Users\SHARATH SACHIN S\aura\aura\artifacts\brain\v1_broken_quality_head\checkpoints\` hold superseded `brain_vision_v1` epoch-21 weights (`SHA-256: ff986fe6...` vs expected `732ff9b5...`) with collapsed quality head (`separation = 0.00173`, `pearson_r = 0.09703`); preserved and not promoted.

### Conservative score reflection & remaining blockers (not overstated)
Scores from the prior audit remain conservative and un-inflated (`AI/ML 7/10`, `Methodology 4/10`, `Model reliability 6/10`, `Backend 7/10`, `Frontend 6/10`, `Security 7/10`, `DevOps/MLOps 7/10`, `Testing/reproducibility 8/10`, `Documentation 7/10`, `Research prototype readiness 5/10`; mean `6.4/10`): DevOps improves modestly from verified Windows native `.venv` + launcher + clean HTTP e2e execution, while `cu132` GPU execution, WSL `.venv` execution, `reproduce_paper.py` Step 5 manifest alignment, recovered/validated 3D BraTS MRI weights, interactive visual/accessibility audit, and external clinical validation remain incomplete/pending.

Remaining work requires: pushing `fix/aura-native-recovery` and inspecting hosted native CI; optional `--torch-index cu132` verification on RTX 3050 and WSL `setup_ubuntu.sh` run; approved MRI exports (`732ff9b5...`) plus labelled validation cohorts; interactive browser visual/a11y testing; and governing model/data license review before any clinical/commercial use.

GitHub delivery status, PR URL, and hosted CI results are recorded in the final PR and branch history.

## Exact file inventory

Status codes: A added, M modified, D removed. No trained binary artifact changed.

```text
D	.dockerignore
M	.env.example
M	.gitattributes
M	.github/workflows/ci.yml
D	.github/workflows/docker.yml
M	.gitignore
D	Dockerfile
M	README.md
M	aura/apps/web/js/console.js
M	aura/apps/web/js/neuroview.js
A	aura/artifacts/model_manifest.json
M	aura/aura_cli.py
M	aura/backend/engines/base/registry.py
A	aura/backend/engines/neuro/availability.py
M	aura/backend/engines/neuro/engine.py
M	aura/backend/vision/brain/checkpoint.py
M	aura/backend/vision/brain/inference.py
M	aura/common/data_governance.py
M	aura/gateway/app.py
M	aura/gateway/security.py
M	aura/ml/vision_cxr/inference.py
M	aura/ml/vision_cxr/model.py
M	aura/pyproject.toml
M	aura/requirements.txt
M	aura/run.bat
M	aura/services/copilot/ollama_client.py
M	aura/services/enterprise/dicom_listener.py
M	aura/services/explain/scorecam.py
M	aura/services/fusion/qmeasure.py
M	aura/services/vision/engine.py
M	aura/tests/test_clinical_honesty.py
A	aura/tests/test_native_recovery.py
M	aura/tests/test_quantum_measurement.py
D	deploy/entrypoint.sh
M	deploy/fetch_models.py
A	deploy/native.py
A	deploy/native_e2e.py
M	deploy/preflight.py
M	deploy/smoke_test.py
A	deploy/tests/test_neuroview_security.cjs
A	deploy/tests/test_smoke_transport.py
D	docker-compose.yml
M	docs/DATA_LICENSES.md
M	docs/DATA_PROVENANCE_REGISTRY.md
A	docs/DEPENDENCY_AUDIT.json
D	docs/DOCKER_DEPLOYMENT.md
M	docs/GRADING_READINESS.md
M	docs/HOSPITAL_IT_INSTALL.md
A	docs/MODEL_RECOVERY.md
A	docs/NATIVE_CHANGELOG.md
A	docs/NATIVE_SETUP.md
M	docs/PITCH_STRATEGY.md
A	docs/SECURITY_REMEDIATION.md
M	docs/audits/AURA_COMPLETE_TECHNICAL_AUDIT.md
M	docs/audits/CODEBASE_REVIEW.md
M	docs/audits/IMPORT_REPAIR_REPORT.md
M	docs/deployment_readiness.md
M	docs/strategy/AURA_QUANTUM_ENGINEERING_AND_RESEARCH_BIBLE.md
M	pyproject.toml
D	requirements-docker.lock
D	requirements-docker.txt
A	requirements-native.lock
A	requirements-native.txt
M	requirements.lock
M	requirements.txt
A	setup_ubuntu.sh
A	setup_windows.bat
A	start_aura.bat
A	start_aura.sh
A	AURA_ENGINEERING_AUDIT.md
A	docs/PERFORMANCE_NATIVE.md
```

Terminal push dry-run: failed because no GitHub authentication was available (GIT_TERMINAL_PROMPT=0); no remote change occurred.
