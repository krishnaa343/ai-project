from fastapi import APIRouter
from typing import List
from pydantic import BaseModel
from shared.constants import ALL_AGENTS

router = APIRouter(prefix="/agents", tags=["Agents Monitoring"])


class AgentDescriptor(BaseModel):
    agent_id: str
    name: str
    owner: str
    core_question: str
    status: str
    deliverable: str


AGENTS_REGISTRY = [
    AgentDescriptor(
        agent_id="agent_1_market_customer",
        name="Market & Customer Intelligence Agent",
        owner="Main Developer",
        core_question="Is there a real market for this business?",
        status="FOUNDATION_READY",
        deliverable="Market Opportunity Report"
    ),
    AgentDescriptor(
        agent_id="agent_2_competitor_strategic",
        name="Competitor & Strategic Intelligence Agent",
        owner="Team Member 1 (External Repo)",
        core_question="How can this business compete successfully?",
        status="EXTERNAL_DEVELOPMENT",
        deliverable="Competitive Intelligence Report"
    ),
    AgentDescriptor(
        agent_id="agent_3_financial_feasibility",
        name="Financial Feasibility & Investment Agent",
        owner="Team Member 1 (External Repo)",
        core_question="Can this business generate sustainable returns?",
        status="EXTERNAL_DEVELOPMENT",
        deliverable="Financial Feasibility Report"
    ),
    AgentDescriptor(
        agent_id="agent_4_operational_regulatory",
        name="Operational & Regulatory Intelligence Agent",
        owner="Main Developer",
        core_question="Can this business be established and operated?",
        status="PLANNED_PHASE_4",
        deliverable="Operational Feasibility Report"
    ),
]


@router.get("", response_model=List[AgentDescriptor])
async def list_registered_agents():
    """Lists registered agents, their development status, ownership and core question."""
    return AGENTS_REGISTRY
