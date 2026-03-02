#!/usr/bin/env python3
import os, sys, json, hashlib, plistlib, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

SCRIPT_ID = "Φ_PTN_EREBOS_EOS_BLACKPINK_HOLE_SEAL_V1"
VERSION = "1.0.0"
CODENAME = "EREBOS-EOS-BLACKPINK-HOLE-SEAL-V1"
PHI = "1.61803398875"
PROTOCOLS = "LEP|SEP|MAAT_PHI"
GREET = "hey quenn."
EOF_SENTINEL = "__PTN_EOF_SENTINEL__"

TARGET_LABELS = [
    "com.ptn.daedalus.receipt.loop",
    "com.ptn.chronos.weaver",
    "com.ptn.sta.kernel",
    "com.ptn.melissa",
]

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha256_path(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def run_cmd(cmd: List[str], timeout: int = 20) -> Tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
        return p.returncode, (p.stdout or ""), (p.stderr or "")
    except Exception as e:
        return 999, "", f"{type(e).__name__}: {e}"

def tail_file(path: Path, max_lines: int = 120, max_bytes: int = 200_000) -> str:
    if not path.exists():
        return ""
    try:
        data = path.read_bytes()
        if len(data) > max_bytes:
            data = data[-max_bytes:]
        text = data.decode("utf-8", errors="replace")
        lines = text.splitlines()
        return "\n".join(lines[-max_lines:])
    except Exception as e:
        return f"[tail_error] {type(e).__name__}: {e}"

def write_text(p: Path, s: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8")

def write_json(p: Path, obj: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

def append_ndjson(p: Path, obj: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def log_event(events_path: Path, event: str, payload: Dict[str, Any]) -> None:
    append_ndjson(events_path, {"ts_utc": utc_now_iso(), "event": event, **payload})

def scan_plists() -> List[Dict[str, Any]]:
    dirs = [
        Path.home() / "Library" / "LaunchAgents",
        Path("/Library/LaunchAgents"),
        Path("/Library/LaunchDaemons"),
    ]
    found: List[Dict[str, Any]] = []
    for d in dirs:
        if not d.exists():
            continue
        for p in sorted(d.glob("*.plist")):
            rec: Dict[str, Any] = {"plist_path": str(p)}
            try:
                raw = p.read_bytes()
                pl = plistlib.loads(raw)
                rec["label"] = pl.get("Label")
                rec["program"] = pl.get("Program")
                rec["program_arguments"] = pl.get("ProgramArguments")
                rec["run_at_load"] = pl.get("RunAtLoad")
                rec["keep_alive"] = pl.get("KeepAlive")
                rec["start_interval"] = pl.get("StartInterval")
                rec["stdout_path"] = pl.get("StandardOutPath")
                rec["stderr_path"] = pl.get("StandardErrorPath")
                rec["plist_parse_error"] = None
            except Exception as e:
                rec["label"] = None
                rec["plist_parse_error"] = f"{type(e).__name__}: {e}"
            found.append(rec)
    return found

def parse_launchctl_list() -> Dict[str, Dict[str, Any]]:
    rc, out, err = run_cmd(["launchctl", "list"], timeout=25)
    table: Dict[str, Dict[str, Any]] = {}
    if rc != 0:
        return {"__error__": {"rc": rc, "stderr": err.strip()}}
    for line in out.splitlines():
        parts = line.strip().split()
        if len(parts) < 3:
            continue
        pid_s, status_s = parts[0], parts[1]
        label = " ".join(parts[2:])
        pid = None
        if pid_s != "-" and pid_s.isdigit():
            pid = int(pid_s)
        try:
            status = int(status_s)
        except Exception:
            continue
        table[label] = {"pid": pid, "status": status}
    return table

def domain_for_plist(plist_path: Path, uid: int) -> Tuple[str, bool]:
    sp = str(plist_path)
    if sp.startswith(str(Path("/Library/LaunchDaemons"))):
        return (f"system/{plist_path.name}", True)
    return (f"gui/{uid}", False)

def service_target(uid: int, label: str) -> str:
    return f"gui/{uid}/{label}"

def cause_from_logs(excerpts: str) -> Dict[str, Any]:
    text = excerpts.lower()
    hits = []
    needles = [
        ("syntaxerror", "SyntaxError"),
        ("modulenotfounderror", "ModuleNotFoundError"),
        ("no such file", "FileNotFound"),
        ("permission denied", "PermissionDenied"),
        ("traceback", "Traceback"),
        ("command not found", "CommandNotFound"),
        ("zsh: parse error", "ShellParseError"),
        ("bash: line", "BashError"),
        ("segmentation fault", "SegFault"),
    ]
    for k, tag in needles:
        if k in text:
            hits.append(tag)
    probable = hits[0] if hits else "Unknown"
    return {"probable": probable, "signals": hits}

def safe_plist_backup(plist_path: Path, stamp: str) -> Optional[str]:
    try:
        b = plist_path.with_suffix(plist_path.suffix + f".bak.{stamp}")
        b.write_bytes(plist_path.read_bytes())
        return str(b)
    except Exception:
        return None

def patch_daedalus_receipt_loop(plist_path: Path, stamp: str) -> Dict[str, Any]:
    result: Dict[str, Any] = {"patched": False, "reason": "", "backup": None}
    try:
        raw = plist_path.read_bytes()
        pl = plistlib.loads(raw)
        args = pl.get("ProgramArguments")
        if not isinstance(args, list) or len(args) < 2:
            result["reason"] = "ProgramArguments not patchable"
            return result
        a0 = str(args[0])
        a1 = str(args[1]) if len(args) > 1 else ""
        if a0 == "/bin/bash" and a1.endswith(".py"):
            backup = safe_plist_backup(plist_path, stamp)
            result["backup"] = backup
            new_args = ["/usr/bin/env", "python3", a1] + [str(x) for x in args[2:]]
            pl["ProgramArguments"] = new_args
            pl.pop("Program", None)
            with plist_path.open("wb") as f:
                plistlib.dump(pl, f, fmt=plistlib.FMT_XML, sort_keys=False)
            result["patched"] = True
            result["reason"] = "Rewired /bin/bash <script.py> to /usr/bin/env python3 <script.py>"
            return result
        result["reason"] = "No rewiring needed"
        return result
    except Exception as e:
        result["reason"] = f"{type(e).__name__}: {e}"
        return result

def launchctl_kickstart(uid: int, label: str) -> Dict[str, Any]:
    tgt = service_target(uid, label)
    rc, out, err = run_cmd(["launchctl", "kickstart", "-k", tgt], timeout=25)
    return {"cmd": f"launchctl kickstart -k {tgt}", "rc": rc, "stdout": out.strip(), "stderr": err.strip()}

def launchctl_bootout_bootstrap(uid: int, plist_path: Path) -> List[Dict[str, Any]]:
    domain, is_system = domain_for_plist(plist_path, uid)
    actions = []
    if is_system:
        actions.append({"cmd": f"skip_system_domain {domain}", "rc": 0, "stdout": "", "stderr": "System domain requires root; skipped."})
        return actions
    rc, out, err = run_cmd(["launchctl", "bootout", f"gui/{uid}", str(plist_path)], timeout=25)
    actions.append({"cmd": f"launchctl bootout gui/{uid} {plist_path}", "rc": rc, "stdout": out.strip(), "stderr": err.strip()})
    rc, out, err = run_cmd(["launchctl", "bootstrap", f"gui/{uid}", str(plist_path)], timeout=25)
    actions.append({"cmd": f"launchctl bootstrap gui/{uid} {plist_path}", "rc": rc, "stdout": out.strip(), "stderr": err.strip()})
    return actions

def readiness(ptn_root: Path) -> Dict[str, Any]:
    stripe_key = os.environ.get("STRIPE_SECRET_KEY", "")
    stripe_present = bool(stripe_key.strip())
    return_url_path = ptn_root / "PTN_CANON" / "ECONOMY" / "STRIPE" / "PTN_STRIPE_RETURN_URL_1_LATEST.json"
    return_url = ""
    if return_url_path.exists():
        try:
            obj = json.loads(return_url_path.read_text(encoding="utf-8"))
            return_url = str(obj.get("return_url") or "")
        except Exception:
            return_url = ""
    return {
        "stripe_secret_present": stripe_present,
        "stripe_secret_hint": (stripe_key[-4:] if stripe_present else ""),
        "return_url_file": str(return_url_path),
        "return_url_present": bool(return_url.strip()),
    }

def main() -> int:
    mode = (sys.argv[1] if len(sys.argv) > 1 else "AUTO").strip().upper()
    ptn_root = Path(os.environ.get("PTN_ROOT", "")).expanduser()
    run_dir = Path(os.environ.get("PTN_RUN_DIR", ""))
    artifacts_dir = Path(os.environ.get("PTN_ARTIFACTS_DIR", ""))
    summary_path = Path(os.environ.get("PTN_SUMMARY_PATH", ""))
    report_path = Path(os.environ.get("PTN_REPORT_PATH", ""))
    events_path = Path(os.environ.get("PTN_EVENTS_PATH", ""))
    ledger_path = Path(os.environ.get("PTN_LEDGER_PATH", ""))
    stamp_utc = os.environ.get("PTN_STAMP_UTC", "")
    uid = os.getuid()

    started_iso = utc_now_iso()
    created_files: List[str] = []
    backups: List[str] = []
    actions: List[Dict[str, Any]] = []
    repairs: List[Dict[str, Any]] = []
    warnings: List[str] = []
    errors: List[str] = []

    print("=== PTN EREBOS EOS BLACKPINK HOLE SEAL ===")
    print(GREET)
    print(f"IDENTITY: {SCRIPT_ID}")
    print(f"CODENAME: {CODENAME}")
    print(f"STAMP_UTC: {stamp_utc}")
    print(f"MODE: {mode}")
    print(f"PROTOCOL: {PROTOCOLS}")
    print(f"PHI: {PHI}")
    print(f"UID: {uid}")
    print(f"PTN_ROOT_RESOLVED: {ptn_root}")
    print("Love Energy Protocol: LEP | SEP | MAAT balance active")

    log_event(events_path, "run_start", {"script_id": SCRIPT_ID, "mode": mode, "stamp_utc": stamp_utc})

    plists = scan_plists()
    launchctl_table = parse_launchctl_list()

    services: List[Dict[str, Any]] = []
    for rec in plists:
        if rec.get("label") in TARGET_LABELS:
            label = rec.get("label")
            li = launchctl_table.get(label) if isinstance(launchctl_table, dict) else None
            if li and "status" in li:
                status = li["status"]
                exit_class = {"class": "ok" if status == 0 else ("signal" if status < 0 else "nonzero")}
                if status < 0:
                    exit_class["signal"] = abs(status)
                else:
                    exit_class["code"] = status
                rec["launchctl_list"] = {"label": label, "pid": li.get("pid"), "last_exit_status": status, "exit_class": exit_class}
            else:
                rec["launchctl_list"] = {"label": label, "pid": None, "last_exit_status": None, "exit_class": {"class": "unknown"}}
            services.append(rec)

    # Collect log excerpts
    for s in services:
        outp = s.get("stdout_path") or ""
        errp = s.get("stderr_path") or ""
        excerpts = ""
        if outp:
            excerpts += f"\n--- STDOUT: {outp} ---\n" + tail_file(Path(outp))
        if errp and errp != outp:
            excerpts += f"\n--- STDERR: {errp} ---\n" + tail_file(Path(errp))
        s["log_excerpt"] = excerpts.strip()
        s["diagnosis"] = cause_from_logs(excerpts)

        # File existence checks
        pa = s.get("program_arguments")
        file_checks = []
        if isinstance(pa, list):
            for i, a in enumerate(pa[:6]):
                ap = Path(str(a)).expanduser()
                if str(a).startswith("/") and (ap.suffix in [".py", ".sh"] or ap.exists()):
                    file_checks.append({"arg_index": i, "path": str(ap), "exists": ap.exists()})
        s["file_checks"] = file_checks

    # SMOKE summary
    smoke_ok = True
    smoke_notes = []
    if "__error__" in launchctl_table:
        smoke_ok = False
        smoke_notes.append(f"launchctl list failed: {launchctl_table['__error__']}")
    if not services:
        smoke_ok = False
        smoke_notes.append("No target services found in scanned plists")

    # APPLY_SAFE
    if mode in ["AUTO", "APPLY_SAFE"] and smoke_ok:
        for s in services:
            label = s.get("label")
            plist_path = Path(s.get("plist_path"))
            # Patch only the clearest miswire
            if label == "com.ptn.daedalus.receipt.loop":
                pr = patch_daedalus_receipt_loop(plist_path, stamp_utc)
                repairs.append({"label": label, "plist_path": str(plist_path), **pr})
                if pr.get("backup"):
                    backups.append(pr["backup"])
                if pr.get("patched"):
                    actions.extend(launchctl_bootout_bootstrap(uid, plist_path))
            # Kickstart if nonzero/signal/unknown
            last = s.get("launchctl_list", {}).get("last_exit_status")
            if last is None or int(last) != 0:
                actions.append(launchctl_kickstart(uid, label))

    # Ledger entry
    rdy = readiness(ptn_root)
    readiness_score = 0
    readiness_score += 50 if rdy["return_url_present"] else 0
    readiness_score += 50 if rdy["stripe_secret_present"] else 0

    ledger_entry = {
        "ts_utc": started_iso,
        "event": "BLACKPINK_HOLE_SEAL_AUDIT",
        "script_id": SCRIPT_ID,
        "mode": mode,
        "readiness_score": readiness_score,
        "targets": TARGET_LABELS,
    }
    append_ndjson(ledger_path, ledger_entry)

    status = "success" if smoke_ok else "failed"

    # Build summary
    suspicious = []
    for s in services:
        li = s.get("launchctl_list", {})
        st = li.get("last_exit_status")
        if st is None or int(st) != 0:
            suspicious.append(s.get("label"))

    summary_lines = []
    summary_lines.append("=== PTN EREBOS EOS BLACKPINK HOLE SEAL ===")
    summary_lines.append(GREET)
    summary_lines.append(f"IDENTITY: {SCRIPT_ID}")
    summary_lines.append(f"VERSION: {VERSION}")
    summary_lines.append(f"STAMP_UTC: {stamp_utc}")
    summary_lines.append(f"MODE: {mode}")
    summary_lines.append(f"PROTOCOL: {PROTOCOLS}")
    summary_lines.append(f"PHI: {PHI}")
    summary_lines.append("")
    summary_lines.append(f"UTC_START: {started_iso}")
    summary_lines.append(f"PTN_ROOT: {ptn_root}")
    summary_lines.append(f"RUN_DIR: {run_dir}")
    summary_lines.append("")
    summary_lines.append(f"SMOKE: {'PASS' if smoke_ok else 'FAIL'}")
    if smoke_notes:
        summary_lines.append("SMOKE notes:")
        for n in smoke_notes:
            summary_lines.append(f"- {n}")
    summary_lines.append("")
    summary_lines.append("TARGET_STATUS:")
    for s in services:
        li = s.get("launchctl_list", {})
        summary_lines.append(f"- {s.get('label')}: pid={li.get('pid')} last_exit_status={li.get('last_exit_status')} class={li.get('exit_class', {}).get('class')}")
    summary_lines.append("")
    summary_lines.append("REVENUE_READINESS:")
    summary_lines.append(f"- return_url_present: {rdy['return_url_present']}")
    summary_lines.append(f"- stripe_secret_present: {rdy['stripe_secret_present']}")
    summary_lines.append(f"- readiness_score: {readiness_score}/100")
    summary_lines.append("")
    summary_lines.append("SUSPICIOUS_LABELS:")
    for lab in suspicious[:25]:
        summary_lines.append(f"- {lab}")
    summary_lines.append("")
    summary_lines.append("UTC_END: " + utc_now_iso())

    write_text(summary_path, "\n".join(summary_lines) + "\n")

    report: Dict[str, Any] = {
        "identity": {
            "script_id": SCRIPT_ID,
            "version": VERSION,
            "created_at_utc": started_iso,
            "phi": PHI,
            "protocols": PROTOCOLS,
            "greeting": GREET,
        },
        "run": {
            "run_id": stamp_utc,
            "mode": mode,
            "status": status,
            "run_dir": str(run_dir),
            "artifacts_dir": str(artifacts_dir),
            "started_utc": started_iso,
            "ended_utc": utc_now_iso(),
        },
        "ptn": {"root": str(ptn_root)},
        "smoke": {"ok": smoke_ok, "notes": smoke_notes},
        "launchd": {
            "dirs_scanned": [
                str(Path.home() / "Library" / "LaunchAgents"),
                "/Library/LaunchAgents",
                "/Library/LaunchDaemons",
            ],
            "target_labels": TARGET_LABELS,
            "services": services,
        },
        "revenue": {"stripe": rdy, "readiness_score": readiness_score},
        "apply": {
            "repairs": repairs,
            "actions": actions,
            "backups": backups,
        },
        "integrity": {},
        "eof_sentinel": EOF_SENTINEL,
    }

    integrity = {}
    for p in [summary_path, report_path, events_path]:
        if p and Path(p).exists():
            integrity[str(p)] = {"sha256": sha256_path(Path(p))}
    if ledger_path.exists():
        integrity[str(ledger_path)] = {"sha256": sha256_path(ledger_path)}
    report["integrity"] = integrity

    write_json(report_path, report)
    log_event(events_path, "run_end", {"status": status, "mode": mode})

    print("=== SUMMARY.txt ===")
    print(summary_path.read_text(encoding="utf-8"))
    print("=== REPORT.json ===")
    print(report_path.read_text(encoding="utf-8"))
    print(EOF_SENTINEL)

    return 0 if smoke_ok else 1

if __name__ == "__main__":
    sys.exit(main())
