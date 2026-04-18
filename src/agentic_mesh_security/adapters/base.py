"""Part of the OntoArc enterprise ontology toolkit."""

from abc import ABC, abstractmethod

from agentic_mesh_security.router.delegation import A2ATaskDelegation


class BaseAgentAdapter(ABC):
    """Abstract adapter for platform-specific agent implementations."""

    @abstractmethod
    async def handle(self, delegation: A2ATaskDelegation) -> bool:
        """Handles an approved delegation."""
