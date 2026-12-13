# Restricted native research operation

AURA has no demonstrated clinical clearance. Keep the current service on localhost. See [NATIVE_SETUP.md](NATIVE_SETUP.md) for installation and startup. Full MRI inference requires validated external weights; its presence in a research architecture diagram does not imply availability.

Before any institutional network use, record the approved research purpose, data-use agreements, ethics requirements, operator accounts, TLS/reverse proxy configuration, host firewall policy and incident response owner. Do not expose the mock DICOM listener without a separate network/security review. Its native default is disabled; explicit activation binds localhost.

Set a site-specific AURA_SITE_ID and use the same identity when reopening that site's database. Configure attributable credentials and rate limits. Use AURA_BOOTSTRAP_ADMIN_PASSWORD only for the first account, then remove it. Never copy credentials into source or reports.

Stop the service before a simple file backup, or use SQLite's online backup API to a private destination. Verify a restore in an isolated environment and verify the audit chain with `python -m aura.aura_cli audit-verify`. A native PostgreSQL deployment needs its own separately managed database service and tested backup/restore procedure. Such a deployment has not been validated in this recovery workspace.

Before upgrading, preserve the database, configuration and approved model exports; record the source commit and dependency lock. Apply migrations to a test copy first. Rolling source back does not roll a database migration back. No public distribution of model artifacts is authorized by these instructions.

See DATA_LICENSES.md, KNOWN_LIMITATIONS.md and AURA_ENGINEERING_AUDIT.md for outstanding provenance, research and verification limits.
