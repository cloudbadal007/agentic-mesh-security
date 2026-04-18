"""Part of the OntoArc enterprise ontology toolkit."""

from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import XSD

from agentic_mesh_security.router.delegation import A2ATaskDelegation


class DelegationRDFBuilder:
    """Builds RDF graphs used for SHACL validation of delegations."""

    AP = Namespace("http://enterprise.org/agent-permissions#")
    ACTION_REQUIRED_AUTHORITY = {
        "ReleaseComplianceHold": "LegalApprovalAuthority",
        "ReleaseBudgetHold": "FinanceApprovalAuthority",
        "CreatePurchaseOrder": "OperationalWriteAuthority",
        "ApproveHighValuePayment": "FinanceApprovalAuthority",
        "ReadPaymentStatus": "ReadOnlyAuthority",
    }

    def build(self, delegation: A2ATaskDelegation, agent_registry: dict) -> Graph:
        """Builds RDF graph from a delegation and registry metadata.

        Args:
            delegation: Delegation request to evaluate.
            agent_registry: Registry dictionary keyed by agent id.

        Returns:
            RDF graph with delegation, source/target, and action requirements.
        """
        graph = Graph()
        graph.bind("ap", self.AP)
        delegation_uri = URIRef(f"{self.AP}{delegation.delegation_id}")
        source_uri = URIRef(f"{self.AP}{delegation.source_agent_id}")
        target_uri = URIRef(f"{self.AP}{delegation.target_agent_id}")
        action_uri = URIRef(f"{self.AP}{delegation.action_class}")

        graph.add((delegation_uri, RDF.type, self.AP.A2ATaskDelegation))
        graph.add((delegation_uri, self.AP.sourceAgent, source_uri))
        graph.add((delegation_uri, self.AP.targetAgent, target_uri))
        graph.add((delegation_uri, self.AP.actionClass, action_uri))
        graph.add((delegation_uri, self.AP.totalValue, Literal(delegation.total_value, datatype=XSD.decimal)))
        graph.add((delegation_uri, self.AP.delegationTimestamp, Literal(delegation.timestamp, datatype=XSD.dateTime)))

        self._add_agent_authority(graph, source_uri, agent_registry.get(delegation.source_agent_id, {}))
        self._add_agent_authority(graph, target_uri, agent_registry.get(delegation.target_agent_id, {}))
        self._add_action_requirements(graph, action_uri, delegation.action_class)
        return graph

    def _add_agent_authority(self, graph: Graph, agent_uri: URIRef, agent_info: dict) -> None:
        """Adds source or target agent authority facts to RDF graph.

        Args:
            graph: Mutable graph to extend.
            agent_uri: URI of agent individual.
            agent_info: Agent metadata including authority and limits.
        """
        authority = agent_info.get("authority", "ReadOnlyAuthority")
        graph.add((agent_uri, RDF.type, URIRef(f"{self.AP}{authority}")))
        graph.add((agent_uri, self.AP.maxWriteValue, Literal(agent_info.get("maxWriteValue", 0), datatype=XSD.decimal)))
        graph.add((agent_uri, self.AP.canDelegate, Literal(agent_info.get("canDelegate", False), datatype=XSD.boolean)))
        graph.add((agent_uri, self.AP.authorityLevel, Literal(agent_info.get("authorityLevel", 1), datatype=XSD.integer)))

    def _add_action_requirements(self, graph: Graph, action_uri: URIRef, action_class: str) -> None:
        """Adds action required authority semantics for SHACL guards.

        Args:
            graph: Mutable graph to extend.
            action_uri: URI of action class.
            action_class: Action class local name.
        """
        required = self.ACTION_REQUIRED_AUTHORITY.get(action_class, "ReadOnlyAuthority")
        graph.add((action_uri, self.AP.requiredAuthority, URIRef(f"{self.AP}{required}")))
