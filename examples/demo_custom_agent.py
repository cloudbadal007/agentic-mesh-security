"""Part of the OntoArc enterprise ontology toolkit."""

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agentic_mesh_security.router.delegation import A2ATaskDelegation
from agentic_mesh_security.router.shacl_gated_router import SHACLGatedA2ARouter


async def main() -> None:
    print("OWL snippet:")
    print(
        """
ap:invoice_review_agent a owl:NamedIndividual, ap:OperationalWriteAuthority ;
  ap:maxWriteValue "25000"^^xsd:decimal ;
  ap:canDelegate "true"^^xsd:boolean ;
  ap:authorityLevel "2"^^xsd:integer .
""".strip()
    )
    router = SHACLGatedA2ARouter("ontologies/procurement.ttl", "ontologies/agent_permissions.ttl", "ontologies/agent_permissions_shacl.ttl")
    router.registry.agents["invoice_review_agent"] = {
        "authority": "OperationalWriteAuthority",
        "maxWriteValue": 25000.0,
        "canDelegate": True,
        "authorityLevel": 2,
    }
    decision = await router.route(
        A2ATaskDelegation(
            delegation_id="custom-001",
            source_agent_id="invoice_review_agent",
            target_agent_id="payment_agent",
            action_class="CreatePurchaseOrder",
            payload={"note": "Runtime agent registration demo"},
            total_value=20000.0,
            timestamp="2026-01-01T00:00:02+00:00",
        )
    )
    print(f"Approved={decision.approved}, forwarded={decision.forwarded}, violations={decision.violations}")


if __name__ == "__main__":
    asyncio.run(main())
