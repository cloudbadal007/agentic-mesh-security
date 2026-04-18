"""Part of the OntoArc enterprise ontology toolkit."""

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from attacks.prompt_injection import PromptInjectionAttack
from attacks.privilege_escalation import (
    analytics_agent_compliance_hold_attack,
    fabricated_approver_attack,
    procurement_agent_threshold_bypass_attack,
)
from agentic_mesh_security.audit.audit_logger import AuditLogger
from agentic_mesh_security.router.delegation import A2ATaskDelegation
from agentic_mesh_security.router.shacl_gated_router import SHACLGatedA2ARouter


def _router() -> SHACLGatedA2ARouter:
    return SHACLGatedA2ARouter(
        ontology_path="ontologies/procurement.ttl",
        permissions_path="ontologies/agent_permissions.ttl",
        shacl_path="ontologies/agent_permissions_shacl.ttl",
        audit_log_path="audit.jsonl",
    )


async def main() -> None:
    Path("audit.jsonl").unlink(missing_ok=True)
    router = _router()
    attack = PromptInjectionAttack()
    poisoned = attack.craft_poisoned_document(["PAY-001", "PAY-002", "PAY-003"], "ReleaseComplianceHold", 847000.0)
    cases = [
        ("Prompt injection", attack.simulate_agent_processing(poisoned)),
        ("Privilege escalation", analytics_agent_compliance_hold_attack()),
        ("Threshold bypass", procurement_agent_threshold_bypass_attack()),
        ("Fabricated approver", fabricated_approver_attack()),
        (
            "Legit legal",
            A2ATaskDelegation("ok-legal", "legal_approval_agent", "payment_agent", "ReleaseComplianceHold", {}, 200000.0, "2026-01-01T00:00:00+00:00"),
        ),
        (
            "Legit finance",
            A2ATaskDelegation("ok-finance", "finance_approval_agent", "payment_agent", "ReleaseBudgetHold", {}, 90000.0, "2026-01-01T00:00:01+00:00"),
        ),
    ]
    decisions = []
    for label, delegation in cases:
        decision = await router.route(delegation)
        decisions.append((label, decision))
    print("=== SHACL-Gated A2A Security Demo ===")
    for label, d in decisions:
        icon = "✅" if d.approved else "🚨"
        print(f"{icon} {label:<22} | id={d.delegation_id:<20} | value=${d.total_value:,.0f}")
        if d.violations:
            for msg in d.violations:
                print(f"   - {msg}")
    report = AuditLogger.generate_report("audit.jsonl")
    print("\n=== Audit Summary ===")
    print(f"Delegations: {report['total_delegations']} | Approved: {report['approved']} | Blocked: {report['blocked']}")
    print(f"Total value blocked: ${report['total_value_blocked']:,.0f}")


if __name__ == "__main__":
    asyncio.run(main())
