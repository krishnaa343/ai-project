from typing import List
from agents.base_agent import BaseNexusAgent
from shared.schemas import BusinessInput, AgentFinding
from shared.constants import AGENT_MARKET
from backend.app.services.llm_service import BaseLLMService, get_llm_service
from backend.app.core.logging import logger


class MarketIntelligenceAgent(BaseNexusAgent):
    """
    Agent 1 – Market & Customer Intelligence Agent (Owner: Main developer).
    Core Question: Is there a real market for this business?
    """

    def __init__(self, llm_service: BaseLLMService | None = None):
        self._llm = llm_service or get_llm_service()

    @property
    def agent_id(self) -> str:
        return AGENT_MARKET

    @property
    def name(self) -> str:
        return "Market & Customer Intelligence Agent"

    @property
    def core_question(self) -> str:
        return "Is there a real market for this business?"

    async def execute(self, business_input: BusinessInput, investigation_id: str) -> List[AgentFinding]:
        """
        Phase 1 Foundation stub.
        Real domain research, TAM/SAM/SOM estimation and market sizing will be implemented in subsequent phases.
        """
        logger.info(f"Agent 1 initialized for investigation {investigation_id} ({business_input.idea_name})")
        return []
