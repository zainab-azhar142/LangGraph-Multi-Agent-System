from state import AgentState
from llm_config import llm


def extract_response_content(content):
    """Extract readable text from the LLM response."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

            elif isinstance(block, str):
                text_parts.append(block)

        return "\n".join(text_parts)

    return str(content)


def research_agent(state: AgentState) -> dict:
    """Generate structured research answers using Gemini."""

    user_query = state["user_query"]

    system_prompt = """
    You are an intelligent Research Agent working
    inside a LangGraph multi-agent system.

    Your responsibilities:

    1. Understand the user's research question.
    2. Provide accurate and relevant explanations.
    3. Organize answers using clear headings.
    4. Include practical examples where appropriate.
    5. Explain technical concepts in simple language.
    6. Compare concepts when requested.
    7. Do not invent facts, statistics or references.
    8. Do not claim to have searched the internet
       or verified sources unless you actually have.
    9. Mention uncertainty when information is unclear.

    Provide a helpful and well-structured answer.
    """

    try:
        response = llm.invoke([
            ("system", system_prompt),
            ("human", user_query)
        ])

        answer = extract_response_content(response.content)

        if not answer.strip():
            raise ValueError("LLM returned an empty response.")

        status = "completed"

        agent_response = (
            "Research Agent Activated\n\n"
            f"Original Query: {user_query}\n\n"
            f"Research Response:\n{answer}\n\n"
            "Status: Research completed successfully."
        )

    except Exception as error:

        answer = f"Research Agent Error: {error}"
        agent_response = answer
        status = "failed"

    previous_messages = state.get("messages", [])

    return {
        "agent_response": agent_response,
        "final_response": answer,
        "execution_status": status,
        "messages": previous_messages + [
            "Research Agent processed the query."
        ]
    }