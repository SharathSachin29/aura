# Native recovery security changes

Serving checkpoint paths use restricted tensor loading (`weights_only=True`) and reject unsupported structures; executable-pickle retry has been removed from brain metadata/network loading and `/v1/model-card` (`aura/gateway/app.py`). Production brain registration checks the unchanged expected hash and strict model compatibility before advertising availability. Trusted training-state resume remains separate from normal serving.

Archive and compressed-MRI intake guards:
- `aura/backend/foundation/mri/io/archive.py` provides `safe_extract_zip`, `inspect_zip_entries`, and `safe_extract_first_file` (path-traversal `..` rejection, symlink rejection, entry-count caps, and streamed uncompressed size caps) across all four ZIP inspection/extraction sites in `neuro/engine.py`, `intake_manager.py`, `adapters/neuro.py`, and `router/detector.py`.
- `aura/gateway/security.py` enforces bounded gzip decompression (`_decompress_gzip_bounded`) on NIfTI content inspection (`parse_nifti_header` and `validate_mri_content`).

Frontend XSS/DOM-injection remediation:
- `neuroview.js`, `fx.js:toast`, `console.js` (upload rejection/safety messages, chat `appendMsg`, sequential `agent` UI, admin audit log table, worklist/longitudinal cards, and removed undefined `parseMarkdown` call in favor of `textContent`), `history.js`, and `quantum.js` sanitize or construct dynamic text as DOM text nodes (`textContent` / `esc()`). Node DOM security tests cover both NeuroView and `fx`/`console` HTML-sink guards.

Device isolation: `AURA_DEVICE` is now honored across `VisionModel`, `BrainVisionEngine.load`, `backend/vision/brain/cli.py`, and `mimic/{performance,training}.py`.

The initial temporary validation environment used PyTorch 2.5.1. That version was rejected during advisory review and is not the delivery pin. The native environment is upgraded to PyTorch 2.15.0 with torchvision 0.29.2; see the current audit for validation results. weights_only is defense in depth, not a license to load arbitrary model files. Continue verifying provenance and manifest hashes.

Primary upstream advisories reviewed on 2026-12-10:

- https://github.com/pytorch/pytorch/security/advisories/GHSA-53q9-r3pm-6pq6 — restricted-loader RCE affecting versions before 2.6.0.
- https://github.com/pytorch/pytorch/security/advisories/GHSA-63cw-57p8-fm3p — restricted-loader memory corruption affecting versions through 2.9.1, patched from 2.10.0.
- https://github.com/pytorch/pytorch/security/advisories/GHSA-v32g-mr63-3j83 — file read affecting 2.14.x, patched in 2.15.0.

NeuroView renders server error messages, labels and voxel counts as text nodes. DOM regression fixtures use markup payloads and reject nonempty HTML sinks. The local copilot client disables inherited HTTP/SOCKS proxies so local prompts are not routed through an environmental proxy. Native HTTP binds localhost. Mock DICOM is opt-in and also binds localhost. Tokens are generated privately and excluded from Git; Windows ACL behavior remains unverified.

A dependency advisory scan is recorded separately in the audit. A clean scan, if obtained, is not a complete security assessment. Production authentication architecture, institutional authorization, restricted medical-data governance and independent security review remain necessary.
