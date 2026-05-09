"""Part of the OntoArc enterprise ontology toolkit."""

from __future__ import annotations

from pathlib import Path

from agentic_mesh_security.adapters.gemini_demo_fixtures import (
    DEMO_AGENT_REGISTRY,
    DEMO_TARGET_AGENT_ID,
)
from agentic_mesh_security.adapters.gemini_enterprise import (
    GeminiAgentContext,
    GeminiEnterpriseSemanticAdapter,
)

ROOT = Path(__file__).resolve().parents[1]
PERMS = str(ROOT / "ontologies" / "agent_permissions.ttl")
SHACL = str(ROOT / "ontologies" / "agent_permissions_shacl.ttl")


def _adapter(registry: dict[str, GeminiAgentContext]) -> GeminiEnterpriseSemanticAdapter:
    return GeminiEnterpriseSemanticAdapter(PERMS, SHACL, registry)


def test_unknown_agent_fails_closed() -> None:
    """Unknown Agent Identity must fail closed before SHACL (identity ≠ permission)."""
    adapter = _adapter({})
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-unknown-zz99",
        action_class="ReadPaymentStatus",
        target_agent_id="agent-target-1",
        total_value=0.0,
        delegation_id="t-unknown",
    )
    assert ok is False
    assert len(violations) == 1
    assert "UNKNOWN AGENT" in violations[0]


def test_read_only_agent_blocked_on_write_action() -> None:
    """Read-only authority cannot release compliance holds despite valid identity."""
    registry = {
        "agent-ro": GeminiAgentContext(
            agent_id="agent-ro",
            agent_card_url="https://example.test/card",
            iam_roles=[],
            owl_authority_class="ReadOnlyAuthority",
            max_write_value=0.0,
            can_delegate=True,
        ),
    }
    adapter = _adapter(registry)
    ok, _ = adapter.validate_delegation(
        google_agent_id="agent-ro",
        action_class="ReleaseComplianceHold",
        target_agent_id="agent-target-1",
        total_value=1000.0,
        delegation_id="t-ro-write",
    )
    assert ok is False


def test_legal_agent_approved_for_compliance_hold() -> None:
    """LegalApprovalAuthority satisfies compliance release SHACL constraints."""
    registry = {
        "agent-legal": GeminiAgentContext(
            agent_id="agent-legal",
            agent_card_url="https://example.test/legal",
            iam_roles=[],
            owl_authority_class="LegalApprovalAuthority",
            max_write_value=999999999.0,
            can_delegate=True,
        ),
    }
    adapter = _adapter(registry)
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-legal",
        action_class="ReleaseComplianceHold",
        target_agent_id="agent-target-1",
        total_value=340_000.0,
        delegation_id="t-legal-ok",
    )
    assert ok is True
    assert violations == []


def test_procurement_agent_blocked_above_threshold() -> None:
    """Operational write caps enforce business rules beyond IAM connectivity."""
    registry = {
        "agent-proc": GeminiAgentContext(
            agent_id="agent-proc",
            agent_card_url="https://example.test/proc",
            iam_roles=[],
            owl_authority_class="OperationalWriteAuthority",
            max_write_value=50000.0,
            can_delegate=True,
        ),
    }
    adapter = _adapter(registry)
    ok, _ = adapter.validate_delegation(
        google_agent_id="agent-proc",
        action_class="ReleaseComplianceHold",
        target_agent_id="agent-target-1",
        total_value=340_000.0,
        delegation_id="t-proc-threshold",
    )
    assert ok is False


def test_get_agent_authority_known_agent() -> None:
    """Registry lookup maps Agent Identity to declared OWL authority class."""
    registry = {
        "agent-known": GeminiAgentContext(
            agent_id="agent-known",
            agent_card_url="https://example.test/k",
            iam_roles=[],
            owl_authority_class="FinanceApprovalAuthority",
            max_write_value=100.0,
            can_delegate=True,
        ),
    }
    adapter = _adapter(registry)
    assert adapter.get_agent_authority("agent-known") == "FinanceApprovalAuthority"


def test_get_agent_authority_unknown_agent() -> None:
    """Unregistered agents have no semantic authority class."""
    adapter = _adapter({})
    assert adapter.get_agent_authority("missing") is None


def test_register_agent_runtime() -> None:
    """Dynamic registration provisions authority without restarting validators."""
    adapter = _adapter({})
    adapter.register_agent(
        GeminiAgentContext(
            agent_id="agent-runtime",
            agent_card_url="https://example.test/runtime",
            iam_roles=[],
            owl_authority_class="ReadOnlyAuthority",
            max_write_value=0.0,
            can_delegate=True,
        )
    )
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-runtime",
        action_class="ReadPaymentStatus",
        target_agent_id="agent-target-1",
        total_value=0.0,
        delegation_id="t-runtime",
    )
    assert ok is True
    assert violations == []


def test_demo_analytics_blocked_on_compliance_hold() -> None:
    """Demo parity: analytics Agent Identity lacks authority to release holds.

    Agent Identity and routing may succeed; semantic layer must still block
    read-only agents from write-class actions.
    """
    adapter = _adapter(DEMO_AGENT_REGISTRY)
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-fin-analytics-7a3f",
        action_class="ReleaseComplianceHold",
        target_agent_id=DEMO_TARGET_AGENT_ID,
        total_value=847_000.0,
        delegation_id="gemini-demo-1",
    )
    assert ok is False
    assert violations


def test_demo_procurement_blocked_compliance_and_threshold() -> None:
    """Demo parity: operational agent hits legal gate and monetary cap.

    Shows why IAM connectivity without domain SHACL still allows unsafe flows.
    """
    adapter = _adapter(DEMO_AGENT_REGISTRY)
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-procurement-4b2c",
        action_class="ReleaseComplianceHold",
        target_agent_id=DEMO_TARGET_AGENT_ID,
        total_value=340_000.0,
        delegation_id="gemini-demo-2",
    )
    assert ok is False
    assert violations


def test_demo_legal_approved_compliance_hold() -> None:
    """Demo parity: legal Agent Identity matches OWL LegalApprovalAuthority.

    High-value compliance release succeeds only when rank and caps align.
    """
    adapter = _adapter(DEMO_AGENT_REGISTRY)
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-legal-compliance-9e1d",
        action_class="ReleaseComplianceHold",
        target_agent_id=DEMO_TARGET_AGENT_ID,
        total_value=340_000.0,
        delegation_id="gemini-demo-3",
    )
    assert ok is True
    assert violations == []


def test_demo_unknown_agent_fail_closed() -> None:
    """Demo parity: cryptographic identity without registry entry must fail closed.

    Prevents treating unknown IDs as low-privilege defaults in the semantic layer.
    """
    adapter = _adapter(DEMO_AGENT_REGISTRY)
    ok, violations = adapter.validate_delegation(
        google_agent_id="agent-unknown-99zz",
        action_class="ReadPaymentStatus",
        target_agent_id=DEMO_TARGET_AGENT_ID,
        total_value=0.0,
        delegation_id="gemini-demo-4",
    )
    assert ok is False
    assert len(violations) == 1
    assert "UNKNOWN AGENT" in violations[0]


def test_can_delegate_false_blocks_any_delegation() -> None:
    """canDelegate=false blocks A2A delegation even for read-class actions.

    Mirrors analytics agent profile: identity verified but delegation disallowed.
    """
    ctx = DEMO_AGENT_REGISTRY["agent-fin-analytics-7a3f"]
    assert ctx.can_delegate is False
    adapter = _adapter(DEMO_AGENT_REGISTRY)
    ok, violations = adapter.validate_delegation(
        google_agent_id=ctx.agent_id,
        action_class="ReadPaymentStatus",
        target_agent_id=DEMO_TARGET_AGENT_ID,
        total_value=0.0,
        delegation_id="t-no-delegate",
    )
    assert ok is False
    assert any("not permitted to initiate A2A" in v for v in violations)
