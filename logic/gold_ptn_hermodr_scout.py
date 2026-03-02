#!/usr/bin/env python3
import os, json
from datetime import datetime, timezone

def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

ptn_root = os.environ.get("PTN_ROOT","")
ptn_core = os.environ.get("PTN_CORE","")
state_dir = os.environ.get("PTN_STATE_DIR","")

payload = {
  "stamp_utc": utc(),
  "agent": "hermodr_scout",
  "ptn_root": ptn_root,
  "ptn_core": ptn_core,
  "note": "Periodic reconciliation heartbeat."
}

if state_dir:
  os.makedirs(state_dir, exist_ok=True)
  with open(os.path.join(state_dir, "hermodr_scout_last.json"), "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

print("Hermodr Scout heartbeat OK:", payload["stamp_utc"])
