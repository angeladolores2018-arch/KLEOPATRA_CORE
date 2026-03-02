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
# PTN_AllInOne_Zeka_Econ_Wallet_Experiments.sh
# Wallet registry + Economia library + Zeka/Econ + Experiments scaffold — tek tik - hey queen

set -e

echo "[PTN] PTN_AllInOne_Zeka_Econ_Wallet_Experiments online - hey queen"

###############################################################################
# 1) Detect PTN root
###############################################################################
if [[ -n "$PTN_ROOT" ]]; then
  ROOT="$PTN_ROOT"
elif [[ -n "$PTN_ENV_ROOT" ]]; then
  ROOT="$PTN_ENV_ROOT"
elif [[ -d "${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE" ]]; then
  ROOT="${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"
else
  ROOT="$(pwd)"
fi

if [[ ! -d "$ROOT" ]]; then
  echo "[PTN] ERROR: PTN root not found at: $ROOT"
  exit 1
fi

export PTN_ROOT="$ROOT"
cd "$ROOT"
echo "[PTN] Using ROOT=$ROOT"

SYSTEM_DIR="$ROOT/PTN_SYSTEM"
mkdir -p "$SYSTEM_DIR"

###############################################################################
# helper: run if exists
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
    echo "[PTN] WARN: $script exists but not executable, fixing chmod +x"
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
# 2) Wallet registry Hermes (Python) — no secrets, just metadata
###############################################################################
SECURITY_DIR="$SYSTEM_DIR/PTN_SECURITY"
mkdir -p "$SECURITY_DIR"

WALLET_PY="$SECURITY_DIR/PTN_WALLET_REGISTRY_HERMES.py"

cat << 'EOF_WALLET_PY' > "$WALLET_PY"
#!/usr/bin/env python3
import os
import json
import uuid
import datetime
from pathlib import Path

SCRIPT_ID = "Φ_PTN_WALLET_REGISTRY_HERMES_v1"

SENSITIVE_KEYS = {
    "privateKey",
    "private_key",
    "mnemonic",
    "seed",
    "secret",
    "entropy",
    "password",
    "xprv",
}


def now_utc_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).replace(microsecond=0).isoformat() + "Z"


def detect_root() -> Path:
    env_root = os.environ.get("PTN_ROOT")
    candidates = []
    if env_root:
        candidates.append(Path(env_root).expanduser())
    candidates.append(Path("${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"))
    candidates.append(Path(".").resolve())

    seen = set()
    ordered = []
    for c in candidates:
        try:
            c = c.resolve()
        except Exception:
            pass
        if c in seen:
            continue
        seen.add(c)
        ordered.append(c)

    for c in ordered:
        if c.exists() and c.is_dir():
            return c
    return Path(".").resolve()


def load_json_safe(path: Path):
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def strip_sensitive(data: dict):
    """Return a copy of wallet metadata without secrets."""
    if not isinstance(data, dict):
        return {}, False

    cleaned = {}
    has_secret = False

    for k, v in data.items():
        if isinstance(k, str) and k in SENSITIVE_KEYS:
            has_secret = True
            continue
        if isinstance(v, (dict, list)):
            continue
        cleaned[k] = v
    return cleaned, has_secret


def main():
    root = detect_root()
    wallet_path = root / "ptn_backups" / "wallets" / "WALLET.json"

    handshake = {
        "script_id": SCRIPT_ID,
        "timestamp_utc": now_utc_iso(),
        "greeting": "hey queen",
        "note": "Registering on-disk wallet into PTN_SECURITY/PTN_WALLET_REGISTRY.json without leaking secrets.",
        "root": str(root),
        "wallet_path": str(wallet_path),
    }

    if not wallet_path.exists():
        report = {
            "handshake": handshake,
            "status": "FAILED — WALLET.json NOT FOUND",
            "id": str(uuid.uuid4()),
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        print()
        print("hey queen")
        return

    wallet_json, err = load_json_safe(wallet_path)
    if err is not None:
        report = {
            "handshake": handshake,
            "status": "FAILED — WALLET.json LOAD ERROR",
            "error": err,
            "id": str(uuid.uuid4()),
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        print()
        print("hey queen")
        return

    address = None
    if isinstance(wallet_json, dict):
        address = wallet_json.get("address")
        if not address and isinstance(wallet_json.get("wallet"), dict):
            address = wallet_json["wallet"].get("address")

    if not address:
        report = {
            "handshake": handshake,
            "status": "FAILED — ADDRESS NOT FOUND IN WALLET.json",
            "id": str(uuid.uuid4()),
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        print()
        print("hey queen")
        return

    addr_lc = str(address).lower()

    # Secretsiz metadata
    cleaned_meta, has_secret = strip_sensitive(wallet_json if isinstance(wallet_json, dict) else {})

    # Registry path
    security_dir = root / "PTN_SYSTEM" / "PTN_SECURITY"
    security_dir.mkdir(parents=True, exist_ok=True)
    registry_path = security_dir / "PTN_WALLET_REGISTRY.json"

    registry = {
        "ptn_wallet_registry": {
            "version": 1,
            "created_utc": now_utc_iso(),
            "wallets": {}
        }
    }

    if registry_path.exists() and registry_path.stat().st_size > 0:
        existing, reg_err = load_json_safe(registry_path)
        if reg_err is None and isinstance(existing, dict):
            registry = existing

    registry.setdefault("ptn_wallet_registry", {})
    reg_core = registry["ptn_wallet_registry"]
    reg_core.setdefault("wallets", {})

    wallet_key = f"wallet_{addr_lc}"
    entry = {
        "address": address,
        "address_lower": addr_lc,
        "source_file": str(wallet_path),
        "registered_utc": now_utc_iso(),
        "has_secret_material": has_secret,
        "labels": [
            "ptn_backups",
            "on_disk_wallet",
        ],
        "meta": cleaned_meta,
    }

    reg_core["wallets"][wallet_key] = entry
    reg_core["updated_utc"] = now_utc_iso()

    with registry_path.open("w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=2)

    report = {
        "handshake": handshake,
        "status": "COMPLETE — WALLET REGISTERED",
        "registry_path": str(registry_path),
        "wallet_key": wallet_key,
        "address": address,
        "has_secret_material": has_secret,
        "id": str(uuid.uuid4()),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print()
    print("hey queen")


if __name__ == "__main__":
    main()
EOF_WALLET_PY

chmod +x "$WALLET_PY"
echo "[PTN] Running PTN_WALLET_REGISTRY_HERMES.py - hey queen"
python3 "$WALLET_PY" || echo "[PTN] WARN: wallet registry run finished with non-zero status (check log above)"

###############################################################################
# 3) Economia library Plutos Hermes — embedded, then run
###############################################################################
LIBRARY_DIR="$SYSTEM_DIR/PTN_LIBRARY"
ECON_DIR="$LIBRARY_DIR/PTN_ECONOMIA"
mkdir -p "$ECON_DIR"

ECON_BOOTSTRAP="$ECON_DIR/Φ_PTN_ECONOMIA_LIBRARY_PLUTOS_HERMES.sh"

cat << 'EOF_ECON_BOOT' > "$ECON_BOOTSTRAP"
#!/usr/bin/env bash
# Φ_PTN_ECONOMIA_LIBRARY_PLUTOS_HERMES
# All-in-one economics library + oracle bootstrapper for PTN — hey queen



echo "[PTN] Φ_PTN_ECONOMIA_LIBRARY_PLUTOS_HERMES online - Love Energy Protocol engaged - MAAT balance aligned - hey queen"

detect_root() {
  if [ -n "${PTN_ENV_ROOT:-}" ] && [ -d "${PTN_ENV_ROOT:-}" ]; then
    printf "%s\n" "$PTN_ENV_ROOT"
    return 0
  fi

  if [ -n "${PTN_ROOT:-}" ] && [ -d "${PTN_ROOT:-}" ]; then
    printf "%s\n" "$PTN_ROOT"
    return 0
  fi

  if [ -d "${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE" ]; then
    printf "%s\n" "${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"
    return 0
  fi

  printf "%s\n" "$(pwd)"
}

PTN_ROOT="$(detect_root)"
echo "[PTN] Using PTN_ROOT=$PTN_ROOT"

SYSTEM_DIR="$PTN_ROOT/PTN_SYSTEM"
LIBRARY_DIR="$SYSTEM_DIR/PTN_LIBRARY"
ECON_DIR="$LIBRARY_DIR/PTN_ECONOMIA"

mkdir -p "$ECON_DIR"

ECON_INDEX_PATH="$ECON_DIR/PTN_ECONOMIA_LIBRARY_INDEX.json"

cat << 'EOF_PTN_ECONOMIA_INDEX' > "$ECON_INDEX_PATH"
{
  "ptn_handshake": {
    "script_id": "Φ_PTN_ECONOMIA_LIBRARY_INDEX_PLUTOS_v1",
    "phi": 1.618033988749895,
    "greeting": "hey queen",
    "protocols": {
      "SEP": "safety_ethics_protocol",
      "LEP": "love_energy_protocol",
      "MAAT": "balance_active"
    },
    "note": "Economics/finance Python package and data-source index for PTN."
  },
  "root_hint": "PTN_CORE/PTN_SYSTEM/PTN_LIBRARY/PTN_ECONOMIA",
  "packages": {
    "core_numeric": [
      {
        "name": "numpy",
        "purpose": "Core numerical arrays and linear algebra.",
        "category": "math_core"
      },
      {
        "name": "pandas",
        "purpose": "Tabular data handling, time series, DataFrame API.",
        "category": "data_frame"
      },
      {
        "name": "scipy",
        "purpose": "Scientific computing: optimization, statistics, linear algebra.",
        "category": "scientific_core"
      }
    ],
    "econometrics": [
      {
        "name": "statsmodels",
        "purpose": "Econometrics and statistical models (OLS, GLS, time series, etc.).",
        "category": "econometrics"
      },
      {
        "name": "linearmodels",
        "purpose": "Panel-data econometrics and advanced linear models.",
        "category": "econometrics"
      },
      {
        "name": "patsy",
        "purpose": "Model specification using formulas (R-style) for statsmodels.",
        "category": "utility"
      }
    ],
    "time_series_and_risk": [
      {
        "name": "arch",
        "purpose": "ARCH/GARCH volatility models for financial time series.",
        "category": "risk_models"
      },
      {
        "name": "pandas-datareader",
        "purpose": "Convenience layer to pull data from online sources.",
        "category": "data_ingestion"
      }
    ],
    "market_data_clients": [
      {
        "name": "yfinance",
        "purpose": "Convenient wrapper for Yahoo! Finance historical data.",
        "category": "market_data"
      }
    ],
    "helpers": [
      {
        "name": "matplotlib",
        "purpose": "Plotting and visualization.",
        "category": "visualization"
      },
      {
        "name": "seaborn",
        "purpose": "High-level statistical data visualization.",
        "category": "visualization"
      }
    ]
  },
  "data_sources": {
    "macro_official_open_data": [
      {
        "id": "world_bank_api",
        "label": "World Bank Open Data API",
        "url": "https://api.worldbank.org/",
        "note": "Global macro indicators; many series can be accessed programmatically."
      },
      {
        "id": "imf_data",
        "label": "IMF Data",
        "url": "https://www.imf.org/en/Data",
        "note": "Macro, balance-of-payments, and financial system level indicators."
      },
      {
        "id": "oecd_data",
        "label": "OECD Data",
        "url": "https://data.oecd.org/",
        "note": "OECD country indicators; labor, education, productivity, etc."
      },
      {
        "id": "ecb_sdw",
        "label": "ECB Statistical Data Warehouse",
        "url": "https://sdw.ecb.europa.eu/",
        "note": "Euro area financial and macroeconomic statistics."
      }
    ],
    "market_data": [
      {
        "id": "yahoo_finance",
        "label": "Yahoo Finance",
        "url": "https://finance.yahoo.com/",
        "note": "Historical prices and basic fundamentals; can be accessed via yfinance."
      }
    ]
  },
  "safety": {
    "notes": [
      "This index is for analysis and learning only.",
      "It is not trading advice, investment advice, or a profit guarantee.",
      "Any use of market data and models must respect law, regulation, and personal risk limits.",
      "The PTN owner remains fully responsible for all economic and financial decisions."
    ]
  },
  "status": "COMPLETE — PTN_ECONOMIA_LIBRARY_INDEX_BUILT"
}
EOF_PTN_ECONOMIA_INDEX

echo "[PTN] Economia library index written to: $ECON_INDEX_PATH"

ECON_ORACLE_PATH="$ECON_DIR/Φ_PTN_ECONOMIA_LIBRARY_ORACLE_PLUTOS.py"

cat << 'EOF_PTN_ECONOMIA_ORACLE' > "$ECON_ORACLE_PATH"
#!/usr/bin/env python3
import datetime
import json
import os
from pathlib import Path
from typing import Any, Dict, Tuple

SCRIPT_ID = "Φ_PTN_ECONOMIA_LIBRARY_ORACLE_PLUTOS_v1"
PHI = 1.618033988749895


def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).replace(microsecond=0).isoformat() + "Z"


def detect_root() -> Path:
    env_root = os.environ.get("PTN_ENV_ROOT")
    candidates = []
    if env_root:
        candidates.append(Path(env_root).expanduser())
    candidates.append(Path("${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-${PTN_ROOT:-/Volumes/ssd4tb}4tb}}4tb}}4tb}}/PTN_CORE"))
    candidates.append(Path(".").resolve())

    seen = set()
    ordered = []
    for c in candidates:
        try:
            c = c.resolve()
        except Exception:
            pass
        if c in seen:
            continue
        seen.add(c)
        ordered.append(c)

    for c in ordered:
        if c.exists() and c.is_dir():
            return c
    return Path(".").resolve()


def load_json(path: Path) -> Tuple[Any, Dict[str, Any]]:
    meta: Dict[str, Any] = {
        "path": str(path),
        "exists": path.exists(),
        "loaded": False,
        "error": None
    }
    if not path.exists():
        return None, meta
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        meta["loaded"] = True
        return data, meta
    except Exception as e:
        meta["error"] = f"{type(e).__name__}: {e}"
        return None, meta


def build_report() -> Dict[str, Any]:
    root = detect_root()
    econ_dir = root / "PTN_SYSTEM" / "PTN_LIBRARY" / "PTN_ECONOMIA"
    index_path = econ_dir / "PTN_ECONOMIA_LIBRARY_INDEX.json"

    index, index_meta = load_json(index_path)

    packages = (index or {}).get("packages") or {}
    data_sources = (index or {}).get("data_sources") or {}

    def count_packages(section: str) -> int:
        items = packages.get(section) or []
        return len(items)

    summary = {
        "core_numeric_count": count_packages("core_numeric"),
        "econometrics_count": count_packages("econometrics"),
        "time_series_and_risk_count": count_packages("time_series_and_risk"),
        "market_data_clients_count": count_packages("market_data_clients"),
        "helpers_count": count_packages("helpers")
    }

    macro_sources = (data_sources.get("macro_official_open_data") or [])
    market_sources = (data_sources.get("market_data") or [])

    report: Dict[str, Any] = {
        "ptn_handshake": {
            "script_id": SCRIPT_ID,
            "phi": PHI,
            "timestamp_utc": utc_now_iso(),
            "greeting": "hey queen",
            "protocols": {
                "SEP": "safety_ethics_protocol",
                "LEP": "love_energy_protocol",
                "MAAT": "balance_active"
            },
            "note": "Economia library oracle snapshot for PTN."
        },
        "root": str(root),
        "paths": {
            "econ_dir": str(econ_dir),
            "econ_index": str(index_path)
        },
        "index_meta": index_meta,
        "summary": {
            "package_sections": summary,
            "macro_sources_count": len(macro_sources),
            "market_sources_count": len(market_sources)
        },
        "packages": packages,
        "data_sources": data_sources,
        "status": "COMPLETE — PTN_ECONOMIA_LIBRARY_ORACLE_BUILT"
    }

    out_path = econ_dir / "PTN_ECONOMIA_LIBRARY_ORACLE_REPORT.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    report["report_path"] = str(out_path)
    return report


def main() -> None:
    report = build_report()
    summary = (report.get("summary") or {})
    section_counts = (summary.get("package_sections") or {})

    print(json.dumps(report, indent=2, ensure_ascii=False))
    print()
    print("=== PTN ECONOMIA LIBRARY ORACLE PLUTOS — SUMMARY ===")
    print("root:", report.get("root"))
    paths = report.get("paths") or {}
    print("econ_index:", paths.get("econ_index"))
    print("econ_oracle_report:", report.get("report_path"))
    print("package_sections:", section_counts)
    print("macro_sources_count:", summary.get("macro_sources_count"))
    print("market_sources_count:", summary.get("market_sources_count"))
    print("status:", report.get("status"))
    print("hey queen")


if __name__ == "__main__":
    main()
EOF_PTN_ECONOMIA_ORACLE

chmod +x "$ECON_ORACLE_PATH"
echo "[PTN] Economia library oracle Python written to: $ECON_ORACLE_PATH"

if command -v python3 >/dev/null 2>&1; then
  echo "[PTN] Detected python3, installing/upgrading core Economia packages (safe, analysis only)..."
  python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
  python3 -m pip install \
    numpy \
    pandas \
    scipy \
    statsmodels \
    linearmodels \
    patsy \
    arch \
    pandas-datareader \
    yfinance \
    matplotlib \
    seaborn || true
  echo "[PTN] Economia Python packages install pass finished."
else
  echo "[PTN] python3 not found; skipping Economia package install."
fi

echo "[PTN] Running Φ_PTN_ECONOMIA_LIBRARY_ORACLE_PLUTOS.py - hey queen"
python3 "$ECON_ORACLE_PATH" || echo "[PTN] WARN: Economia oracle run finished with non-zero status (see log)."

echo "[PTN] Φ_PTN_ECONOMIA_LIBRARY_PLUTOS_HERMES complete - hey queen"
EOF_ECON_BOOT

chmod +x "$ECON_BOOTSTRAP"

echo
echo "[PTN] Stage A — Economia bootstrap"
"$ECON_BOOTSTRAP"

###############################################################################
# 4) Stage B — Existing Zeka/Econ all-in-one (if present)
###############################################################################
echo
echo "[PTN] Stage B — PTN_AllInOne_Zeka_Econ_Agora"
run_if_exists "PTN_AllInOne_Zeka_Econ_Agora.sh"

###############################################################################
# 5) Stage C — Experiments & content scaffold (Intel Stack)
###############################################################################
MINDGARDEN_DIR="$SYSTEM_DIR/PTN_MINDGARDEN"
mkdir -p "$MINDGARDEN_DIR"

EXP_FILE="$MINDGARDEN_DIR/PTN_INTELSTACK_EXPERIMENTS_SCENARIOS.md"

cat << 'EOF_EXP' > "$EXP_FILE"
# PTN IntelStack Experiments — Scaffold (Lawful, No Financial Advice) — hey queen

> This file is an internal PTN scaffold for experimentation.
> It is **not** trading advice, investment advice, or a guarantee of returns.

---

## Experiment 1 — Inbound Article (EN) Clarity & Signal

- **Source**: `PTN_INBOUND_ARTICLE_INTEL_STACK_EN_SEED.md`
- **Goal**: Improve clarity, emotional resonance, and ethical framing for autonomy + AI support.
- **Strict constraints**:
  - No "get rich quick", no "guaranteed returns".
  - No direct trading or investment instructions.
  - Focus on learning, creativity, and realistic benefits.

### Steps

1. Read the EN article seed and highlight:
   - Sentences that feel cold/robotic.
   - Sentences that feel like over-promising.
2. For each highlight, write a safer, warmer, more grounded rewrite.
3. Pass final draft through **Haus des Geldes Hybrid Guardian** module (keyword risk scan).
4. Log:
   - Risk flags (if any).
   - Final "risk_score" from 0–1.
   - Personal reflection: "Would I send this to a friend I love?"

---

## Experiment 2 — DE One-Pager Positioning Test

- **Source**: `PTN_INBOUND_ONEPAGER_INTEL_STACK_DE_SEED.md`
- **Goal**: Find a positioning that is honest, technically clear, but not overwhelming.
- **Constraints**:
  - No performance claims, only capabilities + limitations.
  - Must contain at least one explicit sentence about limits + non-advice.

### Steps

1. Extract 3–5 core value propositions from the DE one-pager.
2. For each value prop, write:
   - A "simple human" version (B1 level German).
   - A "slightly technical" version (for dev/ops).
3. Mark each variant with:
   - Target audience (freelancer, small biz, tech lead, etc.).
4. Run all variants through **Haus des Geldes Hybrid Guardian** and note:
   - Any hype/overpromise patterns.
5. Select 2–3 safest, clearest variants for future landing pages.

---

## Experiment 3 — Narrative Lens: Tutunamayanlar + Shakespeare

- **Sources**:
  - `PTN_LITERARY_ARCHETYPE_TUTUNAMAYANLAR.json`
  - `PTN_LITERARY_ARCHETYPE_SHAKESPEARE_SONNETS.json`
- **Goal**: Design copy that respects human vulnerability and time/attention.

### Steps

1. From **Tutunamayanlar archetype**, note:
   - 2–3 motifs of "outsider", "belonging", "trying to connect".
2. From **Shakespeare Sonnets archetype**, note:
   - 2–3 motifs of time, love, and self-reflection.
3. Design a short **intro paragraph** for a landing page that:
   - Speaks to someone who feels "behind" but not broken.
   - Frames AI + autonomy as gentle tools, not saviours.
4. Make sure the text includes:
   - A limit statement (what it cannot do).
   - A consent/agency statement (user stays in control).
5. Pass the text through **Haus des Geldes Hybrid Guardian** and log risk score.

---

## Logging Template (for each experiment)

For every experiment run, create a small log entry in a new file:

- Path: `PTN_SYSTEM/PTN_MINDGARDEN/PTN_INTELSTACK_EXPERIMENT_LOG_<YYYYMMDD>.md`

Template:

- Timestamp:
- Experiment ID:
- Input texts used:
- Guardian risk score:
- Flags:
- What I learned about:
  - myself
  - my offer
  - my boundaries
- Next tiny step (24h horizon):

> Remember: The system is a mirror + notebook, not a financial oracle.
EOF_EXP

echo "[PTN] Experiments scaffold written to: $EXP_FILE"

echo
echo "[PTN] PTN_AllInOne_Zeka_Econ_Wallet_Experiments complete - hey queen"
