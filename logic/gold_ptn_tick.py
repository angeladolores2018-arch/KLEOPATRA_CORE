#!/usr/bin/env python3
import os, sys, json, time, subprocess
from pathlib import Path

def utc_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return {"cmd": cmd, "rc": p.returncode, "stdout": p.stdout or "", "stderr": p.stderr or ""}

def main():
    ptn_root = os.environ.get("PTN_ROOT", "")
    ptn_core = os.environ.get("PTN_CORE", "")
    log_dir = Path(os.environ.get("PTN_LOG_DIR", ""))
    state_dir = Path(os.environ.get("PTN_STATE_DIR", ""))
    log_dir.mkdir(parents=True, exist_ok=True)
    state_dir.mkdir(parents=True, exist_ok=True)

    activation = Path(ptn_core) / "ptn_agent_activation.py"
    revenue = Path(ptn_core) / "ptn_revenue_tracker.py"

    report = {"stamp_utc": utc_now(), "ptn_root": ptn_root, "ptn_core": ptn_core, "tasks": []}

    for task_name, script_path in [("activation", activation), ("revenue_tracker", revenue)]:
        if not script_path.exists():
            report["tasks"].append({"task": task_name, "status": "MISSING", "path": str(script_path)})
            continue
        r = run(["python3", str(script_path)])
        report["tasks"].append({"task": task_name, "status": "OK" if r["rc"] == 0 else "ERROR", "path": str(script_path), "rc": r["rc"]})
        with (log_dir / "ptn_tick.log").open("a", encoding="utf-8") as f:
            f.write("=== %s | %s ===\n" % (utc_now(), task_name))
            f.write(r["stdout"])
            if r["stderr"]:
                f.write("\n[stderr]\n")
                f.write(r["stderr"])
            f.write("\n")

    (state_dir / "ptn_tick_last.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0

if __name__ == "__main__":
    sys.exit(main())
