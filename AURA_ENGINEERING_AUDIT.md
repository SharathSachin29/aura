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

## Delivery status and remaining blockers

The implementation commit is local. The validation/report commit and patch delivery are recorded in the accompanying Git history. No remote fix commit, PR URL or new CI run exists. GitHub branch creation failed with HTTP 403; a terminal authentication check is recorded separately if attempted. Main has not been overwritten, no force-push was used and no merge occurred.

Remaining work requires: GitHub contents/workflow write access; Windows/WSL backup and target-laptop access; approved MRI exports and labelled validation data; Windows/CUDA and interactive frontend verification; and governing model/data agreement review. A working native application does not establish clinical validity or authorize redistribution.

Useful next research steps are patient-disjoint external evaluation, calibration provenance/coverage under domain shift, verified per-case 3D MRI metrics after recovery, failure/abstention analysis, and matched-budget classical/quantum evaluation. No quantum advantage or new accuracy result is claimed.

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
