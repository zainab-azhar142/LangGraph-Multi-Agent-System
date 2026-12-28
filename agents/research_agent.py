
from llm_config import llm


def research_agent(state):
    user_query = state["user_query"]

    system_prompt = """
    You are an intelligent research assistant
    working inside a multi-agent system.

    Your responsibilities:
    1. Understand the user's research question.
    2. Provide accurate and relevant explanations.
    3. Organize answers using clear headings when useful.
    4. Include examples where appropriate.
    5. Keep the response informative and easy to understand.
    6. Do not claim to have searched the internet
       or verified sources unless you actually have.

    Provide a helpful answer based on your knowledge.
    """

    response = llm.invoke([
        ("system", system_prompt),
        ("human", user_query)
    ])

    answer = response.content

    return {
        "agent_response": answer,
        "final_response": answer,
        "execution_status": "completed",
        "messages": state["messages"] + [
            "Research Agent generated an LLM-based response."
        ]
    }
