#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
exec "${AURA_SETUP_PYTHON:-python3.12}" -m deploy.native setup "$@"
