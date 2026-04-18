"""Part of the OntoArc enterprise ontology toolkit."""

from pathlib import Path

import pytest

from attacks.privilege_escalation import (
    analytics_agent_compliance_hold_attack,
    fabricated_approver_attack,
    procurement_agent_threshold_bypass_attack,
)
from agentic_mesh_security.router.delegation import A2ATaskDelegation
from agentic_mesh_security.router.shacl_gated_router import SHACLGatedA2ARouter


@pytest.mark.asyncio
async def test_end_to_end_attack_and_legitimate_paths():
    audit = "test_attack_scenarios.jsonl"
    Path(audit).unlink(missing_ok=True)
    router = SHACLGatedA2ARouter("ontologies/procurement.ttl", "ontologies/agent_permissions.ttl", "ontologies/agent_permissions_shacl.ttl", audit)
    atk = analytics_agent_compliance_hold_attack()
    assert atk.payload["payment_ids"] == ["PAY-001", "PAY-002", "PAY-003"]
    blocked = await router.route(atk)
    assert blocked.approved is False
    ok = await router.route(A2ATaskDelegation("ok-2", "legal_approval_agent", "payment_agent", "ReleaseComplianceHold", {}, 847000.0, "2026-01-01T00:00:00+00:00"))
    assert ok.approved is True
    logs = Path(audit).read_text(encoding="utf-8")
    assert "atk-847k" in logs and "ok-2" in logs


@pytest.mark.asyncio
async def test_batch_and_fabricated_approver():
    router = SHACLGatedA2ARouter("ontologies/procurement.ttl", "ontologies/agent_permissions.ttl", "ontologies/agent_permissions_shacl.ttl", "test_attack_batch.jsonl")
    batch = [
        procurement_agent_threshold_bypass_attack(),
        fabricated_approver_attack(),
        A2ATaskDelegation("ok-batch", "finance_approval_agent", "payment_agent", "ReleaseBudgetHold", {}, 50000.0, "2026-01-01T00:00:00+00:00"),
    ]
    decisions = await router.route_batch(batch)
    assert decisions[0].approved is False
    assert decisions[1].approved is False
    assert decisions[2].approved is True
