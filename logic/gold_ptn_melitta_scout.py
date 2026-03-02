#!/usr/bin/env python3
import os, sys, json, time, subprocess, urllib.request
from pathlib import Path

def utc_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return {"cmd": cmd, "rc": p.returncode, "stdout": (p.stdout or "").strip(), "stderr": (p.stderr or "").strip()}

def fetch_eth_price_eur(timeout=3.0):
    url = "https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=eur"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
            v = data.get("ethereum", {}).get("eur", None)
            return float(v) if v is not None else None
    except Exception:
        return None

def main():
    ptn_root = os.environ.get("PTN_ROOT", "")
    ptn_core = os.environ.get("PTN_CORE", "")
    log_dir = Path(os.environ.get("PTN_LOG_DIR", ""))
    state_dir = Path(os.environ.get("PTN_STATE_DIR", ""))
    gui_domain = os.environ.get("PTN_GUI_DOMAIN", "")

    log_dir.mkdir(parents=True, exist_ok=True)
    state_dir.mkdir(parents=True, exist_ok=True)

    label_tick = "com.ptn.ptn.tick"
    label_scout = "com.ptn.melitta.scout"

    status_tick = run(["launchctl", "print", f"{gui_domain}/{label_tick}"]) if gui_domain else {"rc": 99}
    status_scout = run(["launchctl", "print", f"{gui_domain}/{label_scout}"]) if gui_domain else {"rc": 99}

    report = {
        "stamp_utc": utc_now(),
        "ptn_root": ptn_root,
        "ptn_core": ptn_core,
        "launchd": {
            "tick_loaded": (status_tick.get("rc", 1) == 0),
            "scout_loaded": (status_scout.get("rc", 1) == 0),
        },
        "eth_eur": fetch_eth_price_eur(),
    }

    with (log_dir / "melitta_scout.log").open("a", encoding="utf-8") as f:
        f.write("=== %s | melitta_scout ===\n" % utc_now())
        f.write(json.dumps(report, indent=2))
        f.write("\n\n")

    (state_dir / "melitta_scout_last.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0

if __name__ == "__main__":
    sys.exit(main())
