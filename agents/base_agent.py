from abc import ABC, abstractmethod
from typing import List
from shared.schemas import BusinessInput, AgentFinding, AgentExecution


class BaseNexusAgent(ABC):
    """
    Abstract interface for all four specialist agents.
    Ensures modularity, uniform findings contracts, and zero coupling.
    """

    @property
    @abstractmethod
    def agent_id(self) -> str:
        """Unique identifier (e.g. 'agent_1_market_customer')."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name."""
        pass

    @property
    @abstractmethod
    def core_question(self) -> str:
        """Foundational inquiry this agent investigates."""
        pass

    @abstractmethod
    async def execute(self, business_input: BusinessInput, investigation_id: str) -> List[AgentFinding]:
        """
        Executes domain research and returns structured evidence-based findings.
        Must use deterministic arithmetic for financial calculations.
        """
        pass
