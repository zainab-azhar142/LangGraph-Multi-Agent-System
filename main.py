
from graph import build_graph
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command


THREAD_ID = "multi-agent-demo"


def clean_response(response):
    """
    Extract readable text from Gemini response content.
    Supports both string and content-block formats.
    """

    if isinstance(response, str):
        return response

    if isinstance(response, list):

        text_parts = []

        for block in response:

            if isinstance(block, dict):

                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

        return "\n".join(text_parts)

    return str(response)


def display_result(result):

    print("\n========== WORKFLOW RESULT ==========")

    print("\nSelected Agent:", result.get("next_agent", "N/A"))

    print("\nAgent Response:")

    response = clean_response(
        result.get("agent_response", "No response available.")
    )

    print(response)

    print("\nExecution Status:",
          result.get("execution_status", "N/A"))

    print("Human Approval:",
          result.get("human_approval", None))

    print("\nExecution History:")

    for message in result.get("messages", []):
        print("-", message)

    print("\n=====================================")


def request_approval():

    while True:

        decision = input(
            "\nApprove this operation? (yes/no): "
        ).strip().lower()

        if decision in ["yes", "y"]:
            return True

        elif decision in ["no", "n"]:
            return False

        print("Please enter yes or no.")


def main():

    with SqliteSaver.from_conn_string(
        "database/checkpoints.sqlite"
    ) as checkpointer:

        app = build_graph(checkpointer)

        config = {
            "configurable": {
                "thread_id": THREAD_ID
            }
        }

        print("\n===================================")
        print("   LANGGRAPH MULTI-AGENT SYSTEM")
        print("===================================")

        print("\n1. Start New Workflow")
        print("2. Resume Interrupted Workflow")

        choice = input("\nSelect option (1/2): ").strip()

        # START NEW WORKFLOW

        if choice == "1":

            user_query = input(
                "\nEnter your query: "
            ).strip()

            if not user_query:
                print("Please enter a valid query.")
                return

            initial_state = {
                "user_query": user_query,
                "next_agent": "",
                "agent_response": "",
                "messages": [],
                "execution_status": "started",
                "approval_required": False,
                "human_approval": None,
                "final_response": ""
            }

            result = app.invoke(
                initial_state,
                config=config
            )

            if result.get("__interrupt__"):

                print("\n===================================")
                print("       HUMAN APPROVAL REQUIRED")
                print("===================================")

                for interruption in result["__interrupt__"]:
                    print(interruption.value)

                print("\nWorkflow paused and saved in SQLite.")
                print(
                    "Restart the application and select option 2 "
                    "to resume."
                )

                return

            display_result(result)

        # RESUME INTERRUPTED WORKFLOW

        elif choice == "2":

            snapshot = app.get_state(config)

            pending = any(
                task.interrupts
                for task in snapshot.tasks
            )

            if not pending:

                print(
                    "\nNo interrupted workflow found "
                    "for this thread."
                )

                return

            print("\nInterrupted workflow found!")
            print("Previous query:", snapshot.values["user_query"])

            approval = request_approval()

            result = app.invoke(
                Command(
                    resume={"approved": approval}
                ),
                config=config
            )

            display_result(result)

        else:

            print("Invalid option. Please select 1 or 2.")


if __name__ == "__main__":
    main()
