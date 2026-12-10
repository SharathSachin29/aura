#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [ ! -x .venv/bin/python ]; then
  echo 'AURA environment missing. Run bash setup_ubuntu.sh first.' >&2
  exit 1
fi
exec .venv/bin/python -m deploy.native start "$@"
