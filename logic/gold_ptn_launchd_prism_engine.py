from __future__ import annotations
import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

PHI = 1.61803398875

@dataclass
class Candidate:
    id: str
    title: str
    plan: list
    safety: float
    reversibility: float
    value: float
    cost: float
    evidence: float
    notes: str = ""

def utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def score(c: Candidate, w: dict) -> float:
    return (c.safety * w['safety'] + c.reversibility * w['reversibility'] + c.value * w['value'] + c.evidence * w['evidence'] - c.cost * w['cost'])

def decide(task: str, context_keys: list[str]) -> dict:
    candidates = [
        Candidate(
            id="A_SAFE_AUDIT",
            title="Audit first, change nothing",
            plan=[
                "Collect evidence (launchctl list, plists, logs paths)",
                "Generate summary and strict JSON report",
                "Recommend next actions"
            ],
            safety=0.95, reversibility=0.95, value=0.70, cost=0.25, evidence=0.90,
            notes=f"Context keys: {context_keys}"
        ),
        Candidate(
            id="B_RESTART_TARGETS",
            title="Restart only suspicious services",
            plan=[
                "Backup touched configs",
                "Kickstart or bootstrap only specific labels",
                "Re-audit to verify stability"
            ],
            safety=0.70, reversibility=0.80, value=0.80, cost=0.45, evidence=0.65,
            notes="Only after audit confidence is high."
        ),
        Candidate(
            id="C_REPAIR_ARCH",
            title="Refactor launchd architecture",
            plan=[
                "Normalize env wrappers",
                "Standardize stdout/stderr paths",
                "Add health checks + backoff"
            ],
            safety=0.55, reversibility=0.40, value=0.90, cost=0.90, evidence=0.50,
            notes="High cost, use when repeated failures occur."
        ),
    ]
    weights = {
        "safety": PHI + 1.0,
        "reversibility": PHI,
        "value": 1.0,
        "evidence": 1.0,
        "cost": PHI - 1.0,
    }
    scores = {c.id: score(c, weights) for c in candidates}
    chosen_id = max(scores, key=lambda k: scores[k])
    return {
        "task": task,
        "candidates": [asdict(c) for c in candidates],
        "weights": weights,
        "scores": scores,
        "chosen_id": chosen_id,
        "generated_at_utc": utc_iso(),
    }

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--task', default='Audit PTN launchd services')
    args = ap.parse_args()
    obj = decide(args.task, ["phi", "protocol"])
    print(json.dumps(obj, indent=2))

if __name__ == '__main__':
    main()

