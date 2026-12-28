
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from state import AgentState
from routing_schema import SupervisorDecision
from llm_config import llm

from agents.research_agent import research_agent
from agents.math_agent import math_agent
from tools.critical_tool import critical_operation


# ==========================================
# 1. LLM-POWERED SUPERVISOR
# ==========================================

supervisor_llm = llm.with_structured_output(
    SupervisorDecision
)


def supervisor(state: AgentState) -> dict:

    user_query = state["user_query"]

    system_prompt = """
    You are the supervisor of a multi-agent AI system.

    Analyze the user's request and select exactly one agent.

    Available agents:

    1. math_agent:
       Select for calculations, arithmetic,
       mathematical problems and numerical reasoning.

    2. research_agent:
       Select for explanations, educational questions,
       research topics, summaries and general knowledge.

    3. critical_operation:
       Select only when the user explicitly requests
       an action such as publishing, deleting, sending,
       or executing a consequential operation.

    Important rules:
    - Understand the meaning and intent of the request.
    - Do not select agents using keywords alone.
    - Never classify an ordinary explanation as a
      critical operation.
    - If the request is ambiguous, select research_agent.
    """

    decision = supervisor_llm.invoke([
        ("system", system_prompt),
        ("human", user_query)
    ])

    selected_agent = decision.selected_agent

    print("\nLLM Supervisor Decision:")
    print("Selected Agent:", selected_agent)
    print("Reasoning:", decision.reasoning)

    return {
        "next_agent": selected_agent,
        "messages": state["messages"] + [
            f"LLM Supervisor selected {selected_agent}",
            f"Reason: {decision.reasoning}"
        ],
        "execution_status": "routing"
    }


# ==========================================
# 2. CRITICAL OPERATION NODE
# ==========================================

def critical_operation_node(state: AgentState) -> dict:

    approval = interrupt({
        "message": "Human approval required!",
        "task": state["user_query"],
        "question": "Do you approve this critical operation?"
    })

    if isinstance(approval, dict):
        approved = approval.get("approved", False)
    else:
        approved = bool(approval)

    if approved:

        result = critical_operation(
            state["user_query"]
        )

        return {
            "human_approval": True,
            "approval_required": True,
            "agent_response": result,
            "final_response": result,
            "execution_status": "completed",
            "messages": state["messages"] + [
                "Human approved the critical operation.",
                "Critical operation executed successfully."
            ]
        }

    rejection_message = (
        "Critical operation rejected by human. "
        "The operation was not executed."
    )

    return {
        "human_approval": False,
        "approval_required": True,
        "agent_response": rejection_message,
        "final_response": rejection_message,
        "execution_status": "rejected",
        "messages": state["messages"] + [
            "Human rejected the critical operation.",
            "Critical operation cancelled."
        ]
    }


# ==========================================
# 3. CONDITIONAL ROUTING
# ==========================================

def route_to_agent(state: AgentState) -> str:

    return state["next_agent"]


# ==========================================
# 4. BUILD LANGGRAPH WORKFLOW
# ==========================================

def build_graph(checkpointer=None):

    builder = StateGraph(AgentState)

    builder.add_node("supervisor", supervisor)

    builder.add_node(
        "research_agent",
        research_agent
    )

    builder.add_node(
        "math_agent",
        math_agent
    )

    builder.add_node(
        "critical_operation",
        critical_operation_node
    )

    builder.add_edge(START, "supervisor")

    builder.add_conditional_edges(
        "supervisor",
        route_to_agent,
        {
            "research_agent": "research_agent",
            "math_agent": "math_agent",
            "critical_operation": "critical_operation"
        }
    )

    builder.add_edge("research_agent", END)
    builder.add_edge("math_agent", END)
    builder.add_edge("critical_operation", END)

    return builder.compile(
        checkpointer=checkpointer
    )
