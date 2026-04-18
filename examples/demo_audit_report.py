"""Part of the OntoArc enterprise ontology toolkit."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agentic_mesh_security.audit.audit_logger import AuditLogger


def _row(cols: list[str], widths: list[int]) -> str:
    return " | ".join(c.ljust(w) for c, w in zip(cols, widths))


def main() -> None:
    report = AuditLogger.generate_report("audit.jsonl")
    print("This is the report your Legal and Compliance teams need")
    print(f"Total events: {len(report['timeline'])}")
    print(f"Approved: {report['approved']} | Blocked: {report['blocked']}")
    print(f"Total value protected: ${report['total_value_blocked']:,.0f}")
    blocked = [e for e in report["timeline"] if e.get("event_type") == "delegation_decision" and not e.get("approved")]
    headers = ["agent", "action", "value", "violations", "timestamp"]
    widths = [20, 24, 12, 10, 28]
    print("\n" + _row(headers, widths))
    print("-" * 104)
    for e in blocked:
        print(_row([e.get("source_agent", ""), e.get("action_class", ""), f"${e.get('total_value', 0):,.0f}", str(len(e.get("violations", []))), e.get("timestamp", "")], widths))
    print("\nAttack type breakdown:")
    for attack_type, count in report["attacks_by_type"].items():
        print(f"- {attack_type}: {count}")


if __name__ == "__main__":
    main()
