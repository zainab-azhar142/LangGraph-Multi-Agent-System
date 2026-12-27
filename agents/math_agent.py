
import ast
import operator
import re

from state import AgentState


def safe_calculate(expression):

    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod
    }

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):
            operation = operators.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator")

            return operation(
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.USub):
                return -evaluate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return evaluate(node.operand)

        raise ValueError("Invalid mathematical expression")

    return evaluate(ast.parse(expression, mode="eval"))


def math_agent(state: AgentState) -> dict:

    query = state["user_query"]

    try:
        tokens = re.findall(
            r"\d+(?:\.\d+)?|[()+\-*/%]",
            query
        )

        expression = " ".join(tokens)

        if not expression:
            raise ValueError("No mathematical expression found")

        result = safe_calculate(expression)

        response = (
            f"Math Agent Activated\n\n"
            f"Expression: {expression}\n"
            f"Result: {result}\n"
            f"Status: Calculation completed."
        )

    except Exception as error:

        response = f"Math Agent Error: {error}"

    return {
        "agent_response": response,
        "messages": state["messages"] + [
            "Math Agent processed the query."
        ],
        "execution_status": "completed"
    }
