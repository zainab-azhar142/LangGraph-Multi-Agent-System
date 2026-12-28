
import os
import uuid
import streamlit as st

from graph import build_graph
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="LangGraph Multi-Agent System",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 LangGraph Multi-Agent System")
st.caption("Supervisor-Based AI Workflow with Human-in-the-Loop")


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "pending_approval" not in st.session_state:
    st.session_state.pending_approval = False

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# ---------------------------------
# HELPER FUNCTION
# ---------------------------------

def clean_response(response):

    if isinstance(response, str):
        return response

    if isinstance(response, list):

        text_parts = []

        for block in response:
            if isinstance(block, dict) and block.get("type") == "text":
                text_parts.append(block.get("text", ""))

        return "\n".join(text_parts)

    return str(response)


def get_app(checkpointer):
    return build_graph(checkpointer)


# ---------------------------------
# SIDEBAR
# ---------------------------------

with st.sidebar:
    st.header("About Project")

    st.write(
        "A supervisor-based multi-agent system "
        "using LangGraph and Google Gemini."
    )

    st.divider()

    st.subheader("Available Agents")
    st.write("🧮 Math Agent")
    st.write("📚 Research Agent")
    st.write("⚠️ Critical Operation")

    st.divider()

    st.caption("Powered by LangGraph + Gemini")


# ---------------------------------
# USER INPUT
# ---------------------------------

st.subheader("Ask Your Question")

user_query = st.text_area(
    "Enter your query:",
    placeholder="Example: Explain Artificial Intelligence",
    height=100
)

if st.button("Run Workflow", type="primary"):

    if not user_query.strip():
        st.warning("Please enter a query.")

    elif st.session_state.pending_approval:
        st.warning("Please resolve the pending approval first.")

    else:

        os.makedirs("database", exist_ok=True)

        try:
            with SqliteSaver.from_conn_string(
                "database/checkpoints.sqlite"
            ) as checkpointer:

                app = get_app(checkpointer)

                config = {
                    "configurable": {
                        "thread_id": st.session_state.thread_id
                    }
                }

                initial_state = {
                    "user_query": user_query.strip(),
                    "next_agent": "",
                    "agent_response": "",
                    "messages": [],
                    "execution_status": "started",
                    "approval_required": False,
                    "human_approval": None,
                    "final_response": ""
                }

                with st.spinner("AI agents are processing your request..."):
                    result = app.invoke(initial_state, config=config)

                if result.get("__interrupt__"):
                    st.session_state.pending_approval = True
                    st.session_state.last_result = result

                else:
                    st.session_state.last_result = result

        except Exception as error:
            st.error(f"Workflow error: {error}")


# ---------------------------------
# HUMAN APPROVAL
# ---------------------------------

if st.session_state.pending_approval:

    st.warning("Human Approval Required")

    result = st.session_state.last_result

    if result and result.get("__interrupt__"):

        for interruption in result["__interrupt__"]:
            details = interruption.value

            st.write("**Task:**", details.get("task", "N/A"))
            st.write("**Question:**", details.get("question", "Approve?"))

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Approve", type="primary"):

            try:
                with SqliteSaver.from_conn_string(
                    "database/checkpoints.sqlite"
                ) as checkpointer:

                    app = get_app(checkpointer)

                    config = {
                        "configurable": {
                            "thread_id": st.session_state.thread_id
                        }
                    }

                    with st.spinner("Resuming workflow..."):
                        result = app.invoke(
                            Command(resume={"approved": True}),
                            config=config
                        )

                    st.session_state.last_result = result
                    st.session_state.pending_approval = False
                    st.rerun()

            except Exception as error:
                st.error(f"Approval error: {error}")

    with col2:
        if st.button("Reject"):

            try:
                with SqliteSaver.from_conn_string(
                    "database/checkpoints.sqlite"
                ) as checkpointer:

                    app = get_app(checkpointer)

                    config = {
                        "configurable": {
                            "thread_id": st.session_state.thread_id
                        }
                    }

                    result = app.invoke(
                        Command(resume={"approved": False}),
                        config=config
                    )

                    st.session_state.last_result = result
                    st.session_state.pending_approval = False
                    st.rerun()

            except Exception as error:
                st.error(f"Rejection error: {error}")


# ---------------------------------
# WORKFLOW RESULT
# ---------------------------------

if (
    st.session_state.last_result
    and not st.session_state.pending_approval
):

    result = st.session_state.last_result

    if not result.get("__interrupt__"):

        st.divider()
        st.subheader("Workflow Result")

        st.write("**Selected Agent:**", result.get("next_agent", "N/A"))

        st.write("**Execution Status:**", result.get("execution_status", "N/A"))

        st.write("**Human Approval:**", result.get("human_approval"))

        st.subheader("Agent Response")

        response = clean_response(
            result.get("agent_response", "")
        )

        st.markdown(response)

        with st.expander("Execution History"):
            for message in result.get("messages", []):
                st.write("•", message)
