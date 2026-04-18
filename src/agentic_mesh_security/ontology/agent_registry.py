"""Part of the OntoArc enterprise ontology toolkit."""

from dataclasses import dataclass, field

from rdflib import Graph, Namespace
from rdflib.namespace import RDF


AP = Namespace("http://enterprise.org/agent-permissions#")


@dataclass
class AgentRegistry:
    """Stores and queries agent authority metadata loaded from ontology."""

    agents: dict[str, dict] = field(default_factory=dict)
    action_authority: dict[str, str] = field(default_factory=dict)

    @classmethod
    def load_from_ontology(cls, permissions_graph: Graph) -> "AgentRegistry":
        """Parses ontology individuals and action requirements into a registry."""
        agents: dict[str, dict] = {}
        action_authority: dict[str, str] = {}

        for subject in permissions_graph.subjects(RDF.type, None):
            local = str(subject).split("#")[-1]
            if local.endswith("_agent"):
                authority = "ReadOnlyAuthority"
                for _, _, obj in permissions_graph.triples((subject, RDF.type, None)):
                    t_local = str(obj).split("#")[-1]
                    if t_local.endswith("Authority"):
                        authority = t_local
                agents[local] = {
                    "authority": authority,
                    "maxWriteValue": float(permissions_graph.value(subject, AP.maxWriteValue, default=0) or 0),
                    "canDelegate": str(permissions_graph.value(subject, AP.canDelegate, default=False)).lower() == "true",
                    "authorityLevel": int(permissions_graph.value(subject, AP.authorityLevel, default=1) or 1),
                }

        for action, _, required in permissions_graph.triples((None, AP.requiredAuthority, None)):
            action_authority[str(action).split("#")[-1]] = str(required).split("#")[-1]

        return cls(agents=agents, action_authority=action_authority)

    def get_agent(self, agent_id: str) -> dict:
        """Returns agent metadata with fail-closed default for unknown agents."""
        return self.agents.get(
            agent_id,
            {
                "authority": "ReadOnlyAuthority",
                "maxWriteValue": 0.0,
                "canDelegate": False,
                "authorityLevel": 1,
            },
        )

    def get_all_agents(self) -> list[dict]:
        """Returns all registered agent metadata for reporting."""
        return [{"agent_id": k, **v} for k, v in self.agents.items()]

    def is_authority(self, agent_id: str, authority_class: str) -> bool:
        """Checks whether an agent has the required authority class."""
        return self.get_agent(agent_id)["authority"] == authority_class

    def get_action_required_authority(self, action_class: str) -> str:
        """Returns action required authority, defaulting to ReadOnlyAuthority."""
        return self.action_authority.get(action_class, "ReadOnlyAuthority")
