"""Part of the OntoArc enterprise ontology toolkit."""

from agentic_mesh_security.adapters.base import BaseAgentAdapter
from agentic_mesh_security.router.delegation import A2ATaskDelegation


class AnalyticsAgentAdapter(BaseAgentAdapter):
    """Simulated Snowflake analytics agent adapter."""

    async def handle(self, delegation: A2ATaskDelegation) -> bool:
        return delegation.action_class == "ReadPaymentStatus"
