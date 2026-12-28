
from typing import Literal
from pydantic import BaseModel, Field


class SupervisorDecision(BaseModel):

    selected_agent: Literal[
        "math_agent",
        "research_agent",
        "critical_operation"
    ] = Field(
        description="The agent selected to handle the user's request."
    )

    reasoning: str = Field(
        description="Brief explanation of why this agent was selected."
    )
