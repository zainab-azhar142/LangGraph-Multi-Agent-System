
import os
import streamlit as st

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


# Load local environment variables
load_dotenv()


# ---------------------------------
# API CONFIGURATION
# ---------------------------------

def get_api_config():

    # First, check Streamlit Cloud Secrets
    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
        model_name = st.secrets.get(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        if api_key:
            return api_key, model_name

    except Exception:
        # Streamlit Secrets unavailable locally
        pass

    # Fall back to local .env file
    api_key = os.getenv("GEMINI_API_KEY")

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. "
            "Configure it in .env or Streamlit Secrets."
        )

    return api_key, model_name


# ---------------------------------
# INITIALIZE GEMINI
# ---------------------------------

api_key, model_name = get_api_config()

llm = ChatGoogleGenerativeAI(
    model=model_name,
    google_api_key=api_key,
    max_retries=3,
    timeout=60
)


# ---------------------------------
# TEST GEMINI CONNECTION
# ---------------------------------

def test_llm():

    print(f"\nTesting model: {model_name}")

    try:

        response = llm.invoke(
            "Reply with exactly: "
            "Gemini connection successful."
        )

        print("\n========== GEMINI TEST ==========")

        content = response.content

        if isinstance(content, list):

            for block in content:

                if isinstance(block, dict):
                    if block.get("type") == "text":
                        print(block.get("text", ""))

        else:
            print(content)

        print("=================================")

    except Exception as error:

        print("\nGemini connection failed.")
        print("Error:", error)


if __name__ == "__main__":
    test_llm()
