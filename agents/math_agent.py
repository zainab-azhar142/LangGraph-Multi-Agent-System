import ast
import operator
import re

from state import AgentState


# Supported mathematical operators
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


def normalize_expression(query: str) -> str:

    expression = query.lower()

    # Convert natural-language operators
    replacements = {
        r"\bmultiplied\s+by\b": "*",
        r"\btimes\b": "*",
        r"\bdivided\s+by\b": "/",
        r"\bplus\b": "+",
        r"\bminus\b": "-",
        r"\bmodulo\b": "%",
        r"\bmod\b": "%",
        r"\bpower\s+of\b": "**",
    }

    for pattern, symbol in replacements.items():
        expression = re.sub(pattern, symbol, expression)

    # Extract mathematical tokens
    tokens = re.findall(
        r"\d+(?:\.\d+)?|\*\*|//|[()+\-*/%]",
        expression
    )

    if not tokens:
        raise ValueError("No mathematical expression found.")

    return " ".join(tokens)


def safe_calculate(expression: str):

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):

            if type(node.value) in (int, float):
                return node.value

            raise ValueError("Invalid number.")

        if isinstance(node, ast.BinOp):

            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow):
                if abs(right) > 100 or abs(left) > 1e10:
                    raise ValueError("Power operation exceeds allowed limits.")

            return operation(left, right)

        if isinstance(node, ast.UnaryOp):

            if isinstance(node.op, ast.USub):
                return -evaluate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return evaluate(node.operand)

        raise ValueError("Invalid mathematical expression.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree)

        if isinstance(result, float) and not float("-inf") < result < float("inf"):
            raise ValueError("Result is outside the supported numeric range.")

        return result

    except ZeroDivisionError:
        raise ValueError("Division by zero is not allowed.")

    except OverflowError:
        raise ValueError("Calculation result is too large.")


def math_agent(state: AgentState) -> dict:

    query = state["user_query"]

    try:

        expression = normalize_expression(query)
        result = safe_calculate(expression)

        response = (
            "Math Agent Activated\n\n"
            f"Original Query: {query}\n"
            f"Expression: {expression}\n"
            f"Result: {result}\n"
            "Status: Calculation completed."
        )

        status = "completed"

    except Exception as error:

        response = f"Math Agent Error: {error}"
        status = "failed"

    return {
        "agent_response": response,
        "messages": state["messages"] + [
            "Math Agent processed the query."
        ],
        "execution_status": status
    }