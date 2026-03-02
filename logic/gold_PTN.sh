#!/usr/bin/env bash
# PTN_GITHUB_KEYCHAIN_BRIDGE_APPLY
if [ -z "${PTN_ROOT:-}" ]; then
  if [ -n "${PTN_ENV_ROOT:-}" ] && [ -d "${PTN_ENV_ROOT:-}" ]; then
    PTN_ROOT="${PTN_ENV_ROOT}"
  elif [ -d "${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE" ]; then
    PTN_ROOT="${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"
  fi
fi
if [ -n "${PTN_ROOT:-}" ] && [ -x "${PTN_ROOT}/00_ONECLICK/PTN_GITHUB_KEYCHAIN_BRIDGE_ONECLICK_V1.sh" ]; then
  "${PTN_ROOT}/00_ONECLICK/PTN_GITHUB_KEYCHAIN_BRIDGE_ONECLICK_V1.sh" >/dev/null 2>&1 || true
fi
# PTN_GITHUB_KEYCHAIN_BRIDGE_APPLY_END

###############################################################################
#  Φ_PTN_COSMIC_ALLINONE_GENESIS_INSTALLER_v1
#  Zero-friction · Shebang-safe · Single-run · PTN rule compliant
###############################################################################



SCRIPT_ID="Φ_PTN_COSMIC_ALLINONE_GENESIS_INSTALLER_v1"
PHI="1.61803398875"

echo "══════════════════════════════════════════════"
echo "   PTN • COSMIC ALL-IN-ONE GENESIS INSTALLER"
echo "══════════════════════════════════════════════"
echo "script_id : ${SCRIPT_ID}"
echo "phi       : ${PHI}"
echo "protocols : { SEP, LEP, MAAT }"
echo "greeting  : hey quenn"
echo

###############################################################################
# 1) Detect PTN ROOT
###############################################################################
detect_root() {
  local candidates=(
    "${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"
    "${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN"
    "/Volumes/PTN_REALM_TEST"
    "$HOME/PTN"
    "$(pwd)"
  )
  for c in "${candidates[@]}"; do
    if [ -d "$c" ]; then
      printf "%s\n" "$c"
      return 0
    fi
  done
  return 1
}

PTN_ROOT="$(detect_root)"
if [ -z "${PTN_ROOT}" ]; then
  echo "[PTN][ERROR] No PTN root found. Aborting."
  exit 1
fi

echo "[PTN] Using PTN_ROOT: ${PTN_ROOT}"

###############################################################################
# 2) Activate virtualenv (optional)
###############################################################################
if [ -d "${PTN_ROOT}/.ptn_env" ] && [ -f "${PTN_ROOT}/.ptn_env/bin/activate" ]; then
  . "${PTN_ROOT}/.ptn_env/bin/activate"
  echo "[PTN] .ptn_env virtualenv activated."
else
  echo "[PTN] WARNING: .ptn_env missing — continuing anyway."
fi

###############################################################################
# 3) Create META folder
###############################################################################
META_DIR="${PTN_ROOT}/system/Meta"
mkdir -p "${META_DIR}"

###############################################################################
# 4) Generate core manifests in one run
###############################################################################
python3 << PY
import os, json, uuid, datetime

root = "${PTN_ROOT}"
timestamp = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()

def write(name, data):
    path = os.path.join("${META_DIR}", name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return path

handshake = {
    "script_id": "${SCRIPT_ID}",
    "phi": ${PHI},
    "timestamp_utc": timestamp,
    "greeting": "hey quenn",
    "protocols": {"SEP": "safety_ethics_protocol", "LEP": "love_energy_protocol", "MAAT": "balance_active"}
}

capability = {
    "ptn_handshake": handshake,
    "ptn_root": root,
    "python3": True,
    "node": True,
    "vscode": True,
    "status": "PTN_CAPABILITY_MAP_READY"
}
cap_path = write("PTN_CAPABILITY_MAP.json", capability)

persistent_mind = {
    "ptn_handshake": handshake,
    "ptn_root": root,
    "persistent_mind_id": str(uuid.uuid4()),
    "cosmic_layers": {
        "djeli": "memory_weaver",
        "sankofa": "knowledge_reclaimer",
        "mami_wata": "subconscious_current"
    },
    "status": "PTN_PERSISTENT_MIND_READY"
}
mind_path = write("PTN_PERSISTENT_COSMIC_MIND.json", persistent_mind)

security_engine = {
    "ptn_handshake": handshake,
    "ptn_root": root,
    "security_engine_id": str(uuid.uuid4()),
    "status": "PTN_SECURITY_ENGINE_READY"
}
sec_path = write("PTN_SECURITY_ENGINE.json", security_engine)

execution_matrix = {
    "ptn_handshake": handshake,
    "ptn_root": root,
    "execution_matrix_id": str(uuid.uuid4()),
    "engine_reference": sec_path,
    "status": "PTN_EXECUTION_MATRIX_READY"
}
matrix_path = write("PTN_SECURITY_EXECUTION_MATRIX.json", execution_matrix)

summary = {
    "status": "COMPLETE",
    "ptn_root": root,
    "capability_json": cap_path,
    "mind_json": mind_path,
    "security_json": sec_path,
    "matrix_json": matrix_path,
    "message": "hey quenn — Cosmic PTN Mind installed"
}

print(json.dumps(summary, indent=2))
PY

echo
echo "══════════════════════════════════════════════"
echo " PTN • COSMIC ALL-IN-ONE GENESIS COMPLETE"
echo "══════════════════════════════════════════════"

