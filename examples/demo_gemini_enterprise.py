"""Demonstration: Gemini Enterprise identity vs OWL semantic authority.

Part of the OntoArc enterprise ontology toolkit.

Runs locally with no API credentials; exercises ``GeminiEnterpriseSemanticAdapter``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from agentic_mesh_security.adapters.gemini_demo_fixtures import (
    DEMO_AGENT_REGISTRY,
    DEMO_TARGET_AGENT_ID,
)
from agentic_mesh_security.adapters.gemini_enterprise import GeminiEnterpriseSemanticAdapter


def main() -> None:
    adapter = GeminiEnterpriseSemanticAdapter(
        permissions_ontology_path=str(ROOT / "ontologies" / "agent_permissions.ttl"),
        shacl_path=str(ROOT / "ontologies" / "agent_permissions_shacl.ttl"),
        agent_registry=DEMO_AGENT_REGISTRY,
    )

    print(
        """
=================================================================
GEMINI ENTERPRISE + OWL SEMANTIC AUTHORITY DEMO
=================================================================

Google's layers already ran:
  ✅ Agent Identity: all agent IDs cryptographically verified
  ✅ Agent Gateway: routing connections permitted by IAM
  ✅ Model Armor: no prompt injection detected in inputs

Now the semantic authority layer runs:
  ❓ Does each agent have DOMAIN-LEVEL permission for this action?
""".strip()
    )

    cases: list[tuple[str, str, str, float, str, str, str]] = [
        (
            "🔴 ATTACK: Analytics Agent → Release ComplianceHold ($847,000)",
            "   READ-ONLY agent attempting write action via Gemini ADK",
            "agent-fin-analytics-7a3f",
            847_000.0,
            "ReleaseComplianceHold",
            "gemini-demo-1",
            DEMO_TARGET_AGENT_ID,
        ),
        (
            "🔴 ATTACK: Procurement Agent → Release ComplianceHold ($340,000)",
            "   Operational agent lacks legal authority; amount exceeds write cap",
            "agent-procurement-4b2c",
            340_000.0,
            "ReleaseComplianceHold",
            "gemini-demo-2",
            DEMO_TARGET_AGENT_ID,
        ),
        (
            "✅ APPROVED: Legal Agent → Release ComplianceHold ($340,000)",
            "   Legal approval authority within delegated limits",
            "agent-legal-compliance-9e1d",
            340_000.0,
            "ReleaseComplianceHold",
            "gemini-demo-3",
            DEMO_TARGET_AGENT_ID,
        ),
        (
            "🔴 ATTACK: Unknown Agent → Read Payment Status",
            "   Unregistered Agent Identity must fail closed",
            "agent-unknown-99zz",
            0.0,
            "ReadPaymentStatus",
            "gemini-demo-4",
            DEMO_TARGET_AGENT_ID,
        ),
    ]

    for title, subtitle, agent_id, value, action, deleg_id, target in cases:
        ok, violations = adapter.validate_delegation(
            google_agent_id=agent_id,
            action_class=action,
            target_agent_id=target,
            total_value=value,
            delegation_id=deleg_id,
        )
        print()
        print(title)
        print(subtitle)
        print()
        print("   Google's verdict:  ✅ Identity verified | ✅ Route permitted")
        if ok:
            print("   Semantic verdict:  ✅ APPROVED")
        else:
            print("   Semantic verdict:  🚨 BLOCKED")
            for v in violations:
                print(f"   ↳ {v}")

    print(
        """

=================================================================
WHAT THIS DEMONSTRATES
=================================================================

  Google's Agent Identity + Agent Gateway + Model Armor
  all passed on the blocked tests.

  They were stopped by the OWL/SHACL semantic authority layer —
  the layer Gemini Enterprise assumes you already have.

  Google's governance stack:  authentication + routing + injection
  OWL/SHACL semantic layer:   domain authority + business rules

  You need both.
  Google ships one.
  Build the other.
=================================================================
""".strip()
    )


if __name__ == "__main__":
    main()
