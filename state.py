
from typing import TypedDict, Optional, List


class AgentState(TypedDict):
    # User input
    user_query: str

    # Supervisor routing
    next_agent: str

    # Agent responses
    agent_response: str

    # Execution tracking
    messages: List[str]
    execution_status: str

    # Human approval
    approval_required: bool
    human_approval: Optional[bool]

    # Final response
    final_response: str
