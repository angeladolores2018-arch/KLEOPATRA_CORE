#!/usr/bin/env bash
set -euo pipefail
VENV='${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE/apps/ptn_ai_hyperion_hf_local_v2/.venv'
PY="$VENV/bin/python"
export PTN_MODEL_PATH=None
exec "$PY" '${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE/apps/ptn_ai_hyperion_hf_local_v2/ptn_ai_cli.py'
