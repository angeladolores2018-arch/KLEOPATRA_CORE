#!/usr/bin/env python3
"""
PTN Prism Demo Runner
Fixes dataclass + dynamic import by inserting the module into sys.modules before exec_module.
Outputs JSON only.
"""
import json
import sys
import importlib.util

ENGINE_PATH = sys.argv[1] if len(sys.argv) > 1 else None
if not ENGINE_PATH:
    raise SystemExit("ENGINE_PATH_REQUIRED")

name = "ptn_prism_agent_engine"
spec = importlib.util.spec_from_file_location(name, ENGINE_PATH)
if spec is None or spec.loader is None:
    raise SystemExit("SPEC_LOAD_FAILED")

mod = importlib.util.module_from_spec(spec)
sys.modules[name] = mod
spec.loader.exec_module(mod)

if not hasattr(mod, "demo"):
    raise SystemExit("DEMO_NOT_FOUND")

out = mod.demo()
print(json.dumps(out, indent=2, ensure_ascii=False))
