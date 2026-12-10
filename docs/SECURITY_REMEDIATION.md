# Native recovery security changes

Serving checkpoint paths use restricted tensor loading and reject unsupported structures; executable-pickle retry has been removed from both brain metadata and network loading. Production brain registration checks the unchanged expected hash and strict model compatibility before advertising availability. Trusted training-state resume remains separate from normal serving.

The initial temporary validation environment used PyTorch 2.5.1. That version was rejected during advisory review and is not the delivery pin. The native environment is upgraded to PyTorch 2.15.0 with torchvision 0.29.2; see the current audit for validation results. weights_only is defense in depth, not a license to load arbitrary model files. Continue verifying provenance and manifest hashes.

Primary upstream advisories reviewed on 2026-12-10:

- https://github.com/pytorch/pytorch/security/advisories/GHSA-53q9-r3pm-6pq6 — restricted-loader RCE affecting versions before 2.6.0.
- https://github.com/pytorch/pytorch/security/advisories/GHSA-63cw-57p8-fm3p — restricted-loader memory corruption affecting versions through 2.9.1, patched from 2.10.0.
- https://github.com/pytorch/pytorch/security/advisories/GHSA-v32g-mr63-3j83 — file read affecting 2.14.x, patched in 2.15.0.

NeuroView renders server error messages, labels and voxel counts as text nodes. DOM regression fixtures use markup payloads and reject nonempty HTML sinks. The local copilot client disables inherited HTTP/SOCKS proxies so local prompts are not routed through an environmental proxy. Native HTTP binds localhost. Mock DICOM is opt-in and also binds localhost. Tokens are generated privately and excluded from Git; Windows ACL behavior remains unverified.

A dependency advisory scan is recorded separately in the audit. A clean scan, if obtained, is not a complete security assessment. Production authentication architecture, institutional authorization, restricted medical-data governance and independent security review remain necessary.
