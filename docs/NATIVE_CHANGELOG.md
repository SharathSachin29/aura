# Native recovery change log — 2026-12-10

- Removed eight obsolete deployment/configuration files after migrating shared dependency and validation logic. Original versions remain in Git history.
- Added Python 3.12 setup/start scripts for Windows and Ubuntu, a native launcher, isolated mutable state, private token generation, writable cache paths and localhost defaults. Startup never triggers training. Windows/CUDA execution remains unverified.
- Preserved native preflight, model fetching, checksum validation, health routes, authentication, transport regression checks and real inference smoke tests. Added a live-server HTTP/asset/inference harness.
- Removed both unsafe brain serving-loader paths, validated checkpoint structure and preserved strict tensor shape/key checks. Added integrity/compatibility-gated MRI availability and UI status.
- Replaced dynamic NeuroView HTML interpolation with DOM text, and disabled inherited proxy routing for local copilot prompts. Mock DICOM is opt-in and localhost-bound.
- Removed unnecessary serving-time ImageNet initialization and verified checkpoint state/output equality. Kept training initialization behavior intact.
- Streamed Score-CAM masks in smaller batches while retaining every default channel and the existing optional channel selection. Fixed quantum baseline caching to include circuit structure rather than recycled object IDs.
- Replaced the temporary legacy torch pin after upstream advisory review; delivery uses PyTorch 2.15.0 / torchvision 0.29.2. Updated other dependencies identified by the advisory scan and regenerated the native lock.
- Added native Python CI, frontend DOM regression checks, verbose test names, faulthandler diagnostics, native HTTP integration and an independent OSV advisory job. Hosted CI cannot be verified until GitHub write access is restored.
- Retained historical scientific/audit documents as dated evidence; their old deployment instructions are superseded by NATIVE_SETUP.md and the current engineering audit.
