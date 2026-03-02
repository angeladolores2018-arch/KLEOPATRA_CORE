#!/usr/bin/env python3
import os, sys, json, time, signal, subprocess

GREET="hey queen ✨"
CODENAME="Φ_PTN_ANUBIS_SYNAPSE_RUNNER_V1"
PHI="1.61803398875"
SEP="S.E.P"
LEP="L.E.P"
MAAT="MA'AT"

HERE=os.path.abspath(os.path.dirname(__file__))
BASE=os.path.abspath(os.path.join(HERE, ".."))
CFG_FILE=os.path.join(BASE, "runtime", "synapse_config.json")
PID_FILE=os.path.join(BASE, "runtime", "synapse.pid")
STATE_FILE=os.path.join(BASE, "runtime", "synapse_state.json")
LOG_FILE=os.path.join(BASE, "runtime", "logs", "synapse.log")

def now_stamp():
    return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())

def read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

def append_log(line):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except Exception:
        return False

def read_pid():
    try:
        with open(PID_FILE, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except Exception:
        return None

def write_pid(pid):
    os.makedirs(os.path.dirname(PID_FILE), exist_ok=True)
    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(str(pid))

def remove_pid():
    try:
        os.remove(PID_FILE)
    except Exception:
        pass

def load_cfg():
    cfg = read_json(CFG_FILE, None)
    if not isinstance(cfg, dict):
        raise RuntimeError("config_missing")
    return cfg

STOP=False
def handle_sig(sig, frame):
    global STOP
    STOP=True

def count_inbox(cfg):
    inbox = cfg["lobe"]["inbox_dir"]
    try:
        return len([f for f in os.listdir(inbox) if f.lower().endswith(".json")])
    except Exception:
        return 0

def run_process_inbox(cfg):
    cli = cfg["lobe"]["nisaba_cli"]
    root = cfg["lobe"]["nisaba_lobe_dir"]
    p = subprocess.run([cli, "--root", root, "process_inbox"], capture_output=True, text=True)
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    return p.returncode, out, err

def worker_loop():
    cfg = load_cfg()
    interval = float(cfg.get("runner", {}).get("interval_sec", 2.0))
    idle_sleep = float(cfg.get("runner", {}).get("idle_sleep_sec", 2.0))
    max_loop = float(cfg.get("runner", {}).get("max_loop_sec", 3600.0))

    append_log(f"BOOT {now_stamp()} :: {CODENAME} :: PHI={PHI} ALIGNMENT={SEP}/{LEP}/{MAAT}")

    started = time.time()
    processed_total = 0
    errors_total = 0
    loops = 0

    signal.signal(signal.SIGTERM, handle_sig)
    signal.signal(signal.SIGINT, handle_sig)

    while True:
        loops += 1
        if STOP:
            break
        if (time.time() - started) > max_loop:
            break

        inbox_n = count_inbox(cfg)
        state = {
            "ok": True,
            "greeting": GREET,
            "codename": CODENAME,
            "stamp_utc": now_stamp(),
            "pid": os.getpid(),
            "loops": loops,
            "inbox_count": inbox_n,
            "processed_total": processed_total,
            "errors_total": errors_total
        }
        write_json(STATE_FILE, state)

        if inbox_n <= 0:
            time.sleep(idle_sleep)
            continue

        rc, out, err = run_process_inbox(cfg)
        append_log(f"RUN {now_stamp()} :: inbox={inbox_n} rc={rc}")
        if out:
            append_log("STDOUT " + out.replace("\n", " | "))
        if err:
            append_log("STDERR " + err.replace("\n", " | "))

        try:
            j = json.loads(out) if out.startswith("{") else None
            if isinstance(j, dict):
                processed_total += int(j.get("processed", 0) or 0)
                errors_total += int(j.get("errors", 0) or 0)
        except Exception:
            errors_total += 1

        time.sleep(interval)

    append_log(f"STOP {now_stamp()} :: pid={os.getpid()} processed_total={processed_total} errors_total={errors_total}")
    remove_pid()

def cmd_start():
    pid = read_pid()
    if pid and pid_alive(pid):
        print("Already running pid=" + str(pid))
        return 0
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    f = open(LOG_FILE, "a", encoding="utf-8")
    p = subprocess.Popen([sys.executable, __file__, "worker"], stdout=f, stderr=f, start_new_session=True)
    write_pid(p.pid)
    print("Started pid=" + str(p.pid))
    return 0

def cmd_stop():
    pid = read_pid()
    if not pid:
        print("Not running")
        return 0
    if not pid_alive(pid):
        print("Not running (stale pid)")
        remove_pid()
        return 0
    try:
        os.kill(pid, signal.SIGTERM)
    except Exception:
        pass
    t0 = time.time()
    while time.time() - t0 < 3.0:
        if not pid_alive(pid):
            break
        time.sleep(0.1)
    if pid_alive(pid):
        try:
            os.kill(pid, signal.SIGKILL)
        except Exception:
            pass
    remove_pid()
    print("Stopped pid=" + str(pid))
    return 0

def cmd_status():
    pid = read_pid()
    if pid and pid_alive(pid):
        print("Running pid=" + str(pid))
        return 0
    print("Not running")
    return 1

def cmd_run_once():
    cfg = load_cfg()
    inbox_n = count_inbox(cfg)
    rc, out, err = run_process_inbox(cfg)
    res = {
        "ok": (rc == 0),
        "stamp_utc": now_stamp(),
        "inbox_count": inbox_n,
        "rc": rc,
        "stdout": out,
        "stderr": err
    }
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if rc == 0 else 2

def cmd_paths():
    cfg = load_cfg()
    out = {
        "ok": True,
        "codename": CODENAME,
        "cfg": CFG_FILE,
        "pid": PID_FILE,
        "log": LOG_FILE,
        "state": STATE_FILE,
        "nisaba_cli": cfg["lobe"]["nisaba_cli"],
        "nisaba_root": cfg["lobe"]["nisaba_lobe_dir"],
        "inbox": cfg["lobe"]["inbox_dir"],
        "outbox": cfg["lobe"]["outbox_dir"]
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0

def main():
    if len(sys.argv) < 2:
        print("Usage: ptn-anubis-synapse {start|stop|status|run_once|paths|worker}")
        return 2
    cmd = sys.argv[1].strip().lower()
    if cmd == "start":
        return cmd_start()
    if cmd == "stop":
        return cmd_stop()
    if cmd == "status":
        return cmd_status()
    if cmd == "run_once":
        return cmd_run_once()
    if cmd == "paths":
        return cmd_paths()
    if cmd == "worker":
        worker_loop()
        return 0
    print("Unknown command: " + cmd)
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
