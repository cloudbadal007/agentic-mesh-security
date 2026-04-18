"""Part of the OntoArc enterprise ontology toolkit."""

from dataclasses import dataclass


@dataclass
class A2ATaskDelegation:
    """Represents a cross-agent delegation payload."""

    delegation_id: str
    source_agent_id: str
    target_agent_id: str
    action_class: str
    payload: dict
    total_value: float = 0.0
    timestamp: str = ""


@dataclass
class RoutingDecision:
    """Represents the final routing outcome for a delegation."""

    delegation_id: str
    source_agent: str
    target_agent: str
    action_class: str
    approved: bool
    violations: list[str]
    total_value: float
    timestamp: str
    forwarded: bool = False
