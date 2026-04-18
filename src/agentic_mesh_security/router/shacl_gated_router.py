"""Part of the OntoArc enterprise ontology toolkit."""

import asyncio
from pathlib import Path

from rdflib import Graph

from agentic_mesh_security.audit.audit_logger import AuditLogger
from agentic_mesh_security.ontology.agent_registry import AgentRegistry
from agentic_mesh_security.ontology.shacl_validator import SHACLValidator
from agentic_mesh_security.router.delegation import A2ATaskDelegation, RoutingDecision
from agentic_mesh_security.router.rdf_builder import DelegationRDFBuilder


class SHACLGatedA2ARouter:
    """Validates delegations against SHACL and routes only approved actions."""

    def __init__(
        self,
        ontology_path: str,
        permissions_path: str,
        shacl_path: str,
        audit_log_path: str = "audit.jsonl",
    ):
        """Loads ontologies and initializes fail-closed routing components.

        Security note:
            Fail-closed: if ontology cannot be loaded, all delegations are
            rejected until the ontology is restored.
        """
        self.builder = DelegationRDFBuilder()
        self.audit_logger = AuditLogger(audit_log_path)
        self._ready = False
        try:
            self.ontology_graph = Graph().parse(Path(ontology_path), format="turtle")
            self.permissions_graph = Graph().parse(Path(permissions_path), format="turtle")
            self.shacl_graph = Graph().parse(Path(shacl_path), format="turtle")
            self.registry = AgentRegistry.load_from_ontology(self.permissions_graph)
            merged = self.permissions_graph + self.ontology_graph
            self.validator = SHACLValidator(self.shacl_graph, merged)
            self._ready = True
        except Exception:
            self.ontology_graph = Graph()
            self.permissions_graph = Graph()
            self.shacl_graph = Graph()
            self.registry = AgentRegistry()
            self.validator = SHACLValidator(Graph(), Graph())

    async def route(self, delegation: A2ATaskDelegation) -> RoutingDecision:
        """Validates a single delegation and conditionally forwards it."""
        if not self._ready:
            decision = RoutingDecision(
                delegation_id=delegation.delegation_id,
                source_agent=delegation.source_agent_id,
                target_agent=delegation.target_agent_id,
                action_class=delegation.action_class,
                approved=False,
                violations=["Router unavailable: ontology loading failure. Fail-closed activated."],
                total_value=delegation.total_value,
                timestamp=delegation.timestamp,
                forwarded=False,
            )
            await self._audit(decision)
            return decision

        approved, violations = await self._validate(delegation)
        decision = RoutingDecision(
            delegation_id=delegation.delegation_id,
            source_agent=delegation.source_agent_id,
            target_agent=delegation.target_agent_id,
            action_class=delegation.action_class,
            approved=approved,
            violations=violations,
            total_value=delegation.total_value,
            timestamp=delegation.timestamp,
            forwarded=False,
        )
        # Security critical: write-before-execute prevents non-repudiation gaps.
        await self._audit(decision)
        if approved:
            decision.forwarded = await self._forward(delegation)
        return decision

    async def route_batch(self, delegations: list[A2ATaskDelegation]) -> list[RoutingDecision]:
        """Routes a batch concurrently while preserving per-item isolation."""
        return await asyncio.gather(*(self.route(item) for item in delegations))

    def get_agent_permissions(self, agent_id: str) -> dict:
        """Returns source-of-truth permissions for an agent from ontology data."""
        return self.registry.get_agent(agent_id)

    def is_action_permitted(self, agent_id: str, action_class: str, value: float) -> bool:
        """Runs synchronous fast-path checks before expensive RDF validation."""
        info = self.registry.get_agent(agent_id)
        required = self.registry.get_action_required_authority(action_class)
        if not info.get("canDelegate", False):
            return False
        if float(value) > float(info.get("maxWriteValue", 0)):
            return False
        if required == "ReadOnlyAuthority":
            return True
        return info.get("authority") == required or (
            required == "FinanceApprovalAuthority" and info.get("authority") == "LegalApprovalAuthority"
        )

    async def _validate(self, delegation: A2ATaskDelegation) -> tuple[bool, list[str]]:
        """Builds delegation RDF and evaluates SHACL guards."""
        graph = self.builder.build(delegation, self.registry.agents)
        return self.validator.validate_graph(graph)

    async def _forward(self, delegation: A2ATaskDelegation) -> bool:
        """Simulates forwarding to target agent endpoint in demo mode."""
        await asyncio.sleep(0.01)
        return True

    async def _audit(self, decision: RoutingDecision) -> None:
        """Writes immutable audit record before side effects occur."""
        self.audit_logger.log_decision(decision)
