#!/usr/bin/env python3
"""
PTN Prism + Agent Engine
English-only outputs and file contents.
Safe-by-default orchestration (dry-run first).
"""

from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional
import json
import time

PHI = 1.61803398875

@dataclass
class Candidate:
    id: str
    title: str
    plan: List[str]
    safety: float
    reversibility: float
    value: float
    cost: float
    evidence: float
    notes: str = ""

@dataclass
class DecisionTrace:
    task: str
    candidates: List[Dict[str, Any]]
    weights: Dict[str, float]
    chosen_id: str
    scores: Dict[str, float]
    generated_at_unix: float

class PrismDecisionEngine:
    def __init__(self, phi: float = PHI):
        self.phi = float(phi)
        self.weights = {
            "safety": self.phi ** 2,
            "reversibility": self.phi,
            "value": 1.0,
            "evidence": 1.0,
            "cost": 1.0 / self.phi,
        }

    def refract(self, task: str, context: Optional[Dict[str, Any]] = None) -> List[Candidate]:
        ctx = context or {}
        c1 = Candidate(
            id="A_SAFE_AUDIT",
            title="Audit first, change nothing",
            plan=[
                "Collect evidence (logs, file mtimes, diffs)",
                "Generate summary and strict JSON report",
                "Recommend next actions"
            ],
            safety=0.95,
            reversibility=0.95,
            value=0.70,
            cost=0.25,
            evidence=0.90,
            notes=f"Context keys: {sorted(list(ctx.keys()))[:10]}"
        )
        c2 = Candidate(
            id="B_MINIMAL_PATCH",
            title="Minimal reversible patch",
            plan=[
                "Create backups of touched files",
                "Apply smallest change set",
                "Re-run audit to verify"
            ],
            safety=0.75,
            reversibility=0.80,
            value=0.80,
            cost=0.45,
            evidence=0.70,
            notes="Only after audit confidence is high."
        )
        c3 = Candidate(
            id="C_FULL_REFACTOR",
            title="Refactor architecture",
            plan=[
                "Design new structure",
                "Migrate modules",
                "Add tests and guardrails"
            ],
            safety=0.55,
            reversibility=0.40,
            value=0.90,
            cost=0.90,
            evidence=0.50,
            notes="High cost, use when repeated failures occur."
        )
        return [c1, c2, c3]

    def score(self, c: Candidate) -> float:
        w = self.weights
        return (
            w["safety"] * c.safety +
            w["reversibility"] * c.reversibility +
            w["value"] * c.value +
            w["evidence"] * c.evidence -
            w["cost"] * c.cost
        )

    def choose(self, task: str, candidates: List[Candidate]) -> DecisionTrace:
        scores = {c.id: self.score(c) for c in candidates}
        chosen_id = max(scores, key=scores.get)
        return DecisionTrace(
            task=task,
            candidates=[asdict(c) for c in candidates],
            weights=dict(self.weights),
            chosen_id=chosen_id,
            scores=scores,
            generated_at_unix=time.time(),
        )

class Agent:
    def __init__(self, name: str, role: str, capabilities: Optional[List[str]] = None):
        self.name = name
        self.role = role
        self.capabilities = capabilities or []

    def sense(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": self.name, "role": self.role, "observation": "No sensors attached.", "task": task}

    def think(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": self.name, "role": self.role, "proposal": "No proposal.", "task": task}

    def act(self, decision: DecisionTrace, context: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "role": self.role,
            "dry_run": dry_run,
            "executed": False,
            "chosen_candidate": decision.chosen_id,
            "message": "Safe-by-default: actions are returned, not executed."
        }

class Orchestrator:
    def __init__(self, agents: List[Agent], engine: Optional[PrismDecisionEngine] = None):
        self.agents = agents
        self.engine = engine or PrismDecisionEngine()

    def run(self, task: str, context: Optional[Dict[str, Any]] = None, dry_run: bool = True) -> Dict[str, Any]:
        ctx = context or {}
        senses = [a.sense(task, ctx) for a in self.agents]
        thoughts = [a.think(task, ctx) for a in self.agents]
        candidates = self.engine.refract(task, ctx)
        decision = self.engine.choose(task, candidates)
        actions = [a.act(decision, ctx, dry_run=dry_run) for a in self.agents]
        return {
            "task": task,
            "dry_run": dry_run,
            "senses": senses,
            "thoughts": thoughts,
            "decision": asdict(decision),
            "actions": actions,
        }

def demo() -> Dict[str, Any]:
    agents = [
        Agent("IRIS", "SENSE", ["signals", "logs"]),
        Agent("HERMES", "THINK", ["planning", "routing"]),
        Agent("HEPHAESTUS", "ACT", ["patching", "tooling"]),
    ]
    orch = Orchestrator(agents)
    return orch.run("Teach PTN prism decision logic and agent loop", {"protocol": "LEP/SEP/MAAT", "phi": PHI}, dry_run=True)

if __name__ == "__main__":
    print(json.dumps(demo(), indent=2, ensure_ascii=False))
