"""Gemini Enterprise Agent Platform — Semantic Authority Adapter.

Part of the OntoArc enterprise ontology toolkit.

Google's Agent Identity answers: who is this agent?
This adapter answers: what is this agent permitted to do?

When you leave Google Cloud, delete this file.
Your OWL ontology and SHACL constraints remain unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import XSD

from agentic_mesh_security.ontology.shacl_validator import SHACLValidator

PERM = Namespace("http://enterprise.org/agent-permissions#")

ACTION_AUTHORITY_MAP: dict[str, str] = {
    "ReleaseComplianceHold": "LegalApprovalAuthority",
    "ReleaseBudgetHold": "FinanceApprovalAuthority",
    "ApproveHighValuePayment": "FinanceApprovalAuthority",
    "CreatePurchaseOrder": "OperationalWriteAuthority",
    "ReadPaymentStatus": "ReadOnlyAuthority",
    "ReadAnalyticsReport": "ReadOnlyAuthority",
}

_AUTHORITY_LEVEL: dict[str, int] = {
    "ReadOnlyAuthority": 1,
    "OperationalWriteAuthority": 2,
    "FinanceApprovalAuthority": 3,
    "LegalApprovalAuthority": 4,
}


@dataclass
class GeminiAgentContext:
    """Runtime context mapping a Google Agent Identity to OWL authority.

    Attributes:
        agent_id: Google Agent Identity ID.
        agent_card_url: A2A Agent Card URL.
        iam_roles: Google Cloud IAM roles bound to the agent.
        owl_authority_class: OWL authority class local name (e.g. ReadOnlyAuthority).
        max_write_value: Maximum monetary delegation value this agent may write.
        can_delegate: Whether the agent may initiate A2A delegations.
    """

    agent_id: str
    agent_card_url: str
    iam_roles: list[str]
    owl_authority_class: str
    max_write_value: float
    can_delegate: bool


class GeminiEnterpriseSemanticAdapter:
    """Semantic authority bridge for Gemini Enterprise Agent Platform.

    QUESTION                        GOOGLE'S LAYER    THIS ADAPTER
    ─────────────────────────────────────────────────────────────
    Is this really agent X?         Agent Identity    —
    Can agent X connect to Y?       Agent Gateway     —
    Is input a prompt injection?    Model Armor       —
    Is this action semantically     —                 SHACL Validation
      permitted for agent X?
    Does this violate business      —                 SHACL Constraints
      rules?

    Google's stack proves identity, routing, and prompt safety. This adapter
    enforces domain-level OWL authority and SHACL business rules on delegations.
    """

    def __init__(
        self,
        permissions_ontology_path: str,
        shacl_path: str,
        agent_registry: dict[str, GeminiAgentContext],
    ) -> None:
        """Loads OWL permissions and SHACL shapes and stores the agent registry.

        Args:
            permissions_ontology_path: Path to Turtle OWL agent permissions.
            shacl_path: Path to Turtle SHACL constraints.
            agent_registry: Map from Google Agent Identity ID to authority context.
        """
        self._permissions_graph = Graph().parse(Path(permissions_ontology_path), format="turtle")
        self._shacl_graph = Graph().parse(Path(shacl_path), format="turtle")
        self._registry: dict[str, GeminiAgentContext] = dict(agent_registry)
        self._validator = SHACLValidator(self._shacl_graph, self._permissions_graph)

    def validate_delegation(
        self,
        google_agent_id: str,
        action_class: str,
        target_agent_id: str,
        total_value: float,
        delegation_id: str,
    ) -> tuple[bool, list[str]]:
        """Validates a delegation using SHACL over OWL agent permissions.

        Args:
            google_agent_id: Cryptographic Agent Identity for the source agent.
            action_class: Local name of the delegated action class.
            target_agent_id: Identifier of the delegation target agent.
            total_value: Monetary value of the delegation.
            delegation_id: Unique delegation identifier.

        Returns:
            Tuple of (conforms, violation messages). Unknown agents fail closed
            with a single explicit registration error and do not raise.
        """
        agent_ctx = self._registry.get(google_agent_id)
        if agent_ctx is None:
            msg = (
                f"🚨 UNKNOWN AGENT: {google_agent_id} has no OWL authority "
                "registration. Fail-closed."
            )
            return False, [msg]

        data_graph = self._build_delegation_rdf(
            agent_ctx=agent_ctx,
            action_class=action_class,
            target_agent_id=target_agent_id,
            total_value=total_value,
            delegation_id=delegation_id,
        )
        return self._validator.validate_graph(data_graph)

    def _build_delegation_rdf(
        self,
        agent_ctx: GeminiAgentContext,
        action_class: str,
        target_agent_id: str,
        total_value: float,
        delegation_id: str,
    ) -> Graph:
        """Builds the delegation data graph for SHACL validation.

        Uses the ``http://enterprise.org/agent-permissions#`` namespace so
        instance data aligns with ``agent_permissions.ttl`` and SHACL targets.

        Args:
            agent_ctx: Registered source agent authority context.
            action_class: Action class local name.
            target_agent_id: Target agent identifier.
            total_value: Delegation value.
            delegation_id: Delegation identifier.

        Returns:
            RDF graph containing the delegation and related authority facts.
        """
        graph = Graph()
        graph.bind("ap", PERM)

        delegation_uri = URIRef(f"{PERM}{delegation_id}")
        source_uri = URIRef(f"{PERM}{agent_ctx.agent_id}")
        target_uri = URIRef(f"{PERM}{target_agent_id}")
        action_uri = URIRef(f"{PERM}{action_class}")

        graph.add((delegation_uri, RDF.type, PERM.A2ATaskDelegation))
        graph.add((delegation_uri, PERM.sourceAgent, source_uri))
        graph.add((delegation_uri, PERM.targetAgent, target_uri))
        graph.add((delegation_uri, PERM.actionClass, action_uri))
        graph.add((delegation_uri, PERM.totalValue, Literal(total_value, datatype=XSD.decimal)))
        graph.add(
            (
                delegation_uri,
                PERM.delegationTimestamp,
                Literal("2026-01-01T00:00:00+00:00", datatype=XSD.dateTime),
            )
        )

        self._add_agent_node(graph, source_uri, agent_ctx)
        target_ctx = self._registry.get(target_agent_id)
        if target_ctx is not None:
            self._add_agent_node(graph, target_uri, target_ctx)
        else:
            self._add_agent_defaults(graph, target_uri)

        required = ACTION_AUTHORITY_MAP.get(action_class, "LegalApprovalAuthority")
        graph.add((action_uri, PERM.requiredAuthority, URIRef(f"{PERM}{required}")))

        return graph

    def _authority_level(self, owl_authority_class: str) -> int:
        """Returns the numeric rank used by high-value SHACL constraints."""
        return _AUTHORITY_LEVEL.get(owl_authority_class, 1)

    def _add_agent_node(self, graph: Graph, agent_uri: URIRef, ctx: GeminiAgentContext) -> None:
        """Adds RDF facts for a registered Gemini agent."""
        graph.add((agent_uri, RDF.type, URIRef(f"{PERM}{ctx.owl_authority_class}")))
        graph.add((agent_uri, PERM.maxWriteValue, Literal(ctx.max_write_value, datatype=XSD.decimal)))
        graph.add((agent_uri, PERM.canDelegate, Literal(ctx.can_delegate, datatype=XSD.boolean)))
        graph.add(
            (
                agent_uri,
                PERM.authorityLevel,
                Literal(self._authority_level(ctx.owl_authority_class), datatype=XSD.integer),
            )
        )

    def _add_agent_defaults(self, graph: Graph, agent_uri: URIRef) -> None:
        """Adds conservative defaults for agents not present in the registry."""
        graph.add((agent_uri, RDF.type, PERM.ReadOnlyAuthority))
        graph.add((agent_uri, PERM.maxWriteValue, Literal(0, datatype=XSD.decimal)))
        graph.add((agent_uri, PERM.canDelegate, Literal(False, datatype=XSD.boolean)))
        graph.add((agent_uri, PERM.authorityLevel, Literal(1, datatype=XSD.integer)))

    def get_agent_authority(self, google_agent_id: str) -> Optional[str]:
        """Returns the OWL authority class for a registered Google agent ID.

        Args:
            google_agent_id: Google Agent Identity ID.

        Returns:
            Authority class local name, or ``None`` if the agent is unknown.
        """
        ctx = self._registry.get(google_agent_id)
        return ctx.owl_authority_class if ctx is not None else None

    def register_agent(self, agent_ctx: GeminiAgentContext) -> None:
        """Registers or replaces an agent in the runtime authority registry.

        Args:
            agent_ctx: Full context for the agent to register.
        """
        self._registry[agent_ctx.agent_id] = agent_ctx
