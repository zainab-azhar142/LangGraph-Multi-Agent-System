
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found in .env"
    )

llm = ChatGoogleGenerativeAI(
    model=model_name,
    google_api_key=api_key,
    max_retries=3,
    timeout=60
)


def test_llm():

    print(f"\nTesting model: {model_name}")

    try:
        response = llm.invoke(
            "Reply with exactly: "
            "Gemini connection successful."
        )

        print("\n========== GEMINI TEST ==========")
        print(response.content)
        print("=================================")

    except Exception as error:
        print("\nGemini connection failed.")
        print("Error:", error)


if __name__ == "__main__":
    test_llm()
