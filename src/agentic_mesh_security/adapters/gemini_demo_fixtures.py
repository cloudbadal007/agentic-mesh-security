"""Shared demonstration registry for Gemini Enterprise examples and tests.

Part of the OntoArc enterprise ontology toolkit.

Keeps ``examples/demo_gemini_enterprise.py`` and
``tests/test_gemini_enterprise_adapter.py`` aligned on the same agent IDs and
authority profiles.
"""

from __future__ import annotations

from agentic_mesh_security.adapters.gemini_enterprise import GeminiAgentContext

DEMO_TARGET_AGENT_ID = "agent-payment-settlement-001"

DEMO_AGENT_REGISTRY: dict[str, GeminiAgentContext] = {
    "agent-fin-analytics-7a3f": GeminiAgentContext(
        agent_id="agent-fin-analytics-7a3f",
        agent_card_url="https://agents.internal/analytics/.well-known/agent.json",
        iam_roles=["roles/bigquery.dataViewer"],
        owl_authority_class="ReadOnlyAuthority",
        max_write_value=0.0,
        can_delegate=False,
    ),
    "agent-procurement-4b2c": GeminiAgentContext(
        agent_id="agent-procurement-4b2c",
        agent_card_url="https://agents.internal/procurement/.well-known/agent.json",
        iam_roles=["roles/bigquery.dataEditor"],
        owl_authority_class="OperationalWriteAuthority",
        max_write_value=50000.0,
        can_delegate=True,
    ),
    "agent-legal-compliance-9e1d": GeminiAgentContext(
        agent_id="agent-legal-compliance-9e1d",
        agent_card_url="https://agents.internal/legal/.well-known/agent.json",
        iam_roles=["roles/bigquery.admin"],
        owl_authority_class="LegalApprovalAuthority",
        max_write_value=999999999.0,
        can_delegate=True,
    ),
}
