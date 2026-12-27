
def critical_operation(task: str) -> str:
    """
    Simulated critical operation.

    This function should only execute
    after receiving human approval.
    """

    print("\nExecuting critical operation...")

    result = (
        f"SUCCESS: Critical operation completed.\n"
        f"Task: {task}\n"
        f"Status: Simulated operation executed."
    )

    return result
