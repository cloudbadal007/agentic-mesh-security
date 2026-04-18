"""Part of the OntoArc enterprise ontology toolkit."""

import pytest

from agentic_mesh_security.router.delegation import A2ATaskDelegation
from agentic_mesh_security.router.shacl_gated_router import SHACLGatedA2ARouter


@pytest.mark.asyncio
async def test_router_allows_legal_and_blocks_unknown():
    router = SHACLGatedA2ARouter("ontologies/procurement.ttl", "ontologies/agent_permissions.ttl", "ontologies/agent_permissions_shacl.ttl", "test_audit_router.jsonl")
    ok = A2ATaskDelegation("r-1", "legal_approval_agent", "payment_agent", "ReleaseComplianceHold", {}, 1000.0, "2026-01-01T00:00:00+00:00")
    blocked = A2ATaskDelegation("r-2", "unknown_agent", "payment_agent", "ReleaseComplianceHold", {}, 1000.0, "2026-01-01T00:00:01+00:00")
    d1 = await router.route(ok)
    d2 = await router.route(blocked)
    assert d1.approved and d1.forwarded
    assert not d2.approved
