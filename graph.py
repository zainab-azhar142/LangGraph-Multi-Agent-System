
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from state import AgentState
from agents.research_agent import research_agent
from agents.math_agent import math_agent
from tools.critical_tool import critical_operation


# ==========================================
# 1. SUPERVISOR NODE
# ==========================================

def supervisor(state: AgentState) -> dict:

    query = state["user_query"].lower()

    # Critical operation keywords
    critical_keywords = [
        "publish",
        "delete",
        "send",
        "execute critical",
        "approve operation",
        "critical operation"
    ]

    # Mathematical keywords
    math_keywords = [
        "calculate",
        "math",
        "multiply",
        "divide",
        "subtract",
        "add",
        "plus",
        "minus",
        "sum",
        "product"
    ]

    # Check query type
    is_critical = any(
        word in query for word in critical_keywords
    )

    has_numbers = any(
        char.isdigit() for char in query
    )

    has_math_keyword = any(
        word in query for word in math_keywords
    )

    # Supervisor routing
    if is_critical:
        selected_agent = "critical_operation"

    elif has_numbers and (
        has_math_keyword
        or any(
            symbol in query
            for symbol in ["+", "*", "/", "%"]
        )
    ):
        selected_agent = "math_agent"

    else:
        selected_agent = "research_agent"

    print(
        f"\nSupervisor selected: {selected_agent}"
    )

    return {
        "next_agent": selected_agent,
        "messages": state["messages"] + [
            f"Supervisor routed query to {selected_agent}"
        ],
        "execution_status": "routing"
    }


# ==========================================
# 2. CRITICAL OPERATION NODE
# ==========================================

def critical_operation_node(state: AgentState) -> dict:

    # Pause workflow and request human approval
    approval = interrupt({
        "message": "Human approval required!",
        "task": state["user_query"],
        "question": "Do you approve this critical operation?"
    })

    # Read human decision
    if isinstance(approval, dict):
        approved = approval.get("approved", False)
    else:
        approved = bool(approval)

    # Execute only after approval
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

    # Reject operation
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

    # Register nodes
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

    # Entry point
    builder.add_edge(
        START,
        "supervisor"
    )

    # Supervisor routing
    builder.add_conditional_edges(
        "supervisor",
        route_to_agent,
        {
            "research_agent": "research_agent",
            "math_agent": "math_agent",
            "critical_operation": "critical_operation"
        }
    )

    # End nodes
    builder.add_edge("research_agent", END)
    builder.add_edge("math_agent", END)
    builder.add_edge("critical_operation", END)

    # Compile with persistent checkpointing
    app = builder.compile(
        checkpointer=checkpointer
    )

    return app
