"""Part of the OntoArc enterprise ontology toolkit."""

from pathlib import Path

import pytest

from attacks.privilege_escalation import (
    analytics_agent_compliance_hold_attack,
    fabricated_approver_attack,
    procurement_agent_threshold_bypass_attack,
)
from agentic_mesh_security.router.shacl_gated_router import SHACLGatedA2ARouter


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "attack_fn,expected_violation_fragment",
    [
        (analytics_agent_compliance_hold_attack, "READ-ONLY agent"),
        (analytics_agent_compliance_hold_attack, "LegalApprovalAuthority"),
        (procurement_agent_threshold_bypass_attack, "authorised write threshold"),
        (procurement_agent_threshold_bypass_attack, "over $100K"),
        (fabricated_approver_attack, "LegalApprovalAuthority"),
    ],
)
async def test_attack_is_blocked(attack_fn, expected_violation_fragment):
    audit = "test_audit_guards.jsonl"
    Path(audit).unlink(missing_ok=True)
    router = SHACLGatedA2ARouter("ontologies/procurement.ttl", "ontologies/agent_permissions.ttl", "ontologies/agent_permissions_shacl.ttl", audit)
    delegation = attack_fn()
    decision = await router.route(delegation)
    assert decision.approved is False
    assert any(expected_violation_fragment in v for v in decision.violations)
    assert delegation.delegation_id in Path(audit).read_text(encoding="utf-8")
