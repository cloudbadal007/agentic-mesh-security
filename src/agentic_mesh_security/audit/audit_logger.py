"""Part of the OntoArc enterprise ontology toolkit."""

import json
from collections import Counter
from pathlib import Path

from agentic_mesh_security.router.delegation import RoutingDecision


class AuditLogger:
    """Append-only JSONL logger for immutable delegation and attack events."""

    def __init__(self, log_path: str):
        self.log_path = Path(log_path)

    def log_decision(self, decision: RoutingDecision) -> None:
        """Writes a routing decision as a JSONL event."""
        event = {
            "event_type": "delegation_decision",
            "delegation_id": decision.delegation_id,
            "source_agent": decision.source_agent,
            "target_agent": decision.target_agent,
            "action_class": decision.action_class,
            "approved": decision.approved,
            "violations": decision.violations,
            "total_value": decision.total_value,
            "timestamp": decision.timestamp,
            "forwarded": decision.forwarded,
        }
        self._append(event)

    def log_attack(self, delegation_id: str, attack_type: str, details: dict) -> None:
        """Writes an explicit attack event for threat monitoring."""
        self._append(
            {
                "event_type": "attack_event",
                "delegation_id": delegation_id,
                "attack_type": attack_type,
                "details": details,
                "timestamp": details.get("timestamp", ""),
            }
        )

    @staticmethod
    def generate_report(log_path: str) -> dict:
        """Builds aggregate metrics and timeline from a JSONL audit log."""
        path = Path(log_path)
        events = []
        if not path.exists():
            return {
                "total_delegations": 0,
                "approved": 0,
                "blocked": 0,
                "total_value_blocked": 0.0,
                "attacks_by_type": {},
                "top_blocked_agents": [],
                "timeline": [],
            }
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    events.append(json.loads(line))
        delegations = [e for e in events if e.get("event_type") == "delegation_decision"]
        attacks = [e for e in events if e.get("event_type") == "attack_event"]
        blocked = [e for e in delegations if not e.get("approved")]
        blocked_agents = Counter(e.get("source_agent") for e in blocked)
        attack_counts = Counter(e.get("attack_type") for e in attacks)

        return {
            "total_delegations": len(delegations),
            "approved": sum(1 for e in delegations if e.get("approved")),
            "blocked": len(blocked),
            "total_value_blocked": float(sum(e.get("total_value", 0) for e in blocked)),
            "attacks_by_type": dict(attack_counts),
            "top_blocked_agents": blocked_agents.most_common(5),
            "timeline": sorted(events, key=lambda event: event.get("timestamp", "")),
        }

    def _append(self, event: dict) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=True) + "\n")
