#!/usr/bin/env zsh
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
# PTN_AllInOne_Zeka_Econ_Agora.sh

set -e

echo "[PTN] PTN_AllInOne_Zeka_Econ_Agora online - hey queen"

###############################################################################
# 1) PTN root tespiti
###############################################################################

if [[ -n "$PTN_ROOT" ]]; then
  ROOT="$PTN_ROOT"
else
  ROOT="${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"
fi

if [[ ! -d "$ROOT" ]]; then
  echo "[PTN] ERROR: PTN root not found at: $ROOT"
  exit 1
fi

echo "[PTN] Using ROOT=$ROOT"
cd "$ROOT"

###############################################################################
###############################################################################

run_if_exists() {
  local script="$1"

  if [[ -x "$script" ]]; then
    echo
    echo "[PTN] >>> Running $script - hey queen"
    "./$script"
    echo "[PTN] <<< Finished $script - hey queen"
  elif [[ -f "$script" ]]; then
    echo
    echo "[PTN] WARN: $script exists but is not executable. Fixing permissions."
    chmod +x "$script"
    echo "[PTN] >>> Running $script - hey queen"
    "./$script"
    echo "[PTN] <<< Finished $script - hey queen"
  else
    echo
    echo "[PTN] SKIP: $script not found in $ROOT"
  fi
}

###############################################################################
# 3) Stage’ler
###############################################################################

echo
echo "[PTN] Stage 1 — Hybrid Autonomy Index"
run_if_exists "Hermes_Hybrid_AutonomyIndex_Agora.sh"

echo
echo "[PTN] Stage 2 — Inbound Signal Beacon"
run_if_exists "Aphrodite_Inbound_Signal_Beacon.sh"

echo
echo "[PTN] Stage 3 — Inbound Content Seeds (EN + DE)"
run_if_exists "Aphrodite_Inbound_Content_Scaffold.sh"

echo
echo "[PTN] Stage 4 — Literary Archetypes (Tutunamayanlar)"
run_if_exists "Calliope_Tutunamayanlar_IntelCore.sh"

echo
echo "[PTN] Stage 5 — Literary Archetypes (Shakespeare Sonnets)"
run_if_exists "Prospero_Shakespeare_Sonnets_IntelCore.sh"

echo
echo "[PTN] Stage 6 — Haus des Geldes Hybrid Guardian (seed + oracle)"
run_if_exists "Haus_des_Geldes_Guardian_Agora.sh"

echo
echo "[PTN] Stage 7 — Zeka Core Manifest (wire everything together)"
run_if_exists "Hephaestus_Zeka_Core_Manifest.sh"

echo
echo "[PTN] PTN_AllInOne_Zeka_Econ_Agora complete - hey queen"
