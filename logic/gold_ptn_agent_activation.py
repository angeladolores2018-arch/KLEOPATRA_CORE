#!/usr/bin/env python3
"""
PTN Agent Activation - SENSE THINK ACT Loop
Run: python3 ptn_agent_activation.py
"""
import json, time
from pathlib import Path
from datetime import datetime, timezone

AGENTS_DIR = Path.home() / ".ptn_runtime" / "PTN_AGENTS"
REGISTRY = AGENTS_DIR / "ptn_agent_registry.json"

def sense_environment():
    """SENSE: Read current state"""
    if not REGISTRY.exists():
        return {"agents": [], "status": "NO_REGISTRY"}
    
    registry = json.loads(REGISTRY.read_text())
    return {
        "agents": registry.get("agents", []),
        "count": len(registry.get("agents", [])),
        "status": "ACTIVE"
    }

def think_strategy(state):
    """THINK: Decide what to do"""
    if state["status"] == "NO_REGISTRY":
        return "CREATE_REGISTRY"
    
    if state["count"] == 0:
        return "NO_AGENTS_REGISTERED"
    
    return "AGENTS_READY"

def act_execution(decision):
    """ACT: Execute decision"""
    if decision == "AGENTS_READY":
        return "Agents are registered and ready for tasks"
    elif decision == "NO_AGENTS_REGISTERED":
        return "Register agents using PTN agent system"
    elif decision == "CREATE_REGISTRY":
        return "Initialize agent registry first"
    
    return "Unknown state"

if __name__ == "__main__":
    print("=" * 60)
    print("PTN SENSE-THINK-ACT ACTIVATION")
    print("=" * 60)
    
    # Run SENSE-THINK-ACT loop
    state = sense_environment()
    print(f"[SENSE] {json.dumps(state, indent=2)}")
    
    decision = think_strategy(state)
    print(f"[THINK] Decision: {decision}")
    
    result = act_execution(decision)
    print(f"[ACT] Result: {result}")
    
    print("=" * 60)
