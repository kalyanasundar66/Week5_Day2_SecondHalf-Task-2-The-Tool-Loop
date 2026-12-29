import json

from tools.tool_functions import (
    get_order_status,
    get_customer,
    calculate_discount
)


TOOL_FUNCTIONS = {
    "get_order_status": get_order_status,
    "get_customer": get_customer,
    "calculate_discount": calculate_discount
}


def execute_tool(tool_name: str, arguments: dict) -> str:
    """
    Execute a tool by its name and return its result as JSON.
    """

    if tool_name not in TOOL_FUNCTIONS:
        return json.dumps({
            "error": f"Unknown tool: {tool_name}"
        })

    try:
        function = TOOL_FUNCTIONS[tool_name]

        result = function(**arguments)

        return json.dumps(result, indent=2)

    except (TypeError, ValueError) as error:
        return json.dumps({
            "error": str(error)
        })

    except Exception as error:
        return json.dumps({
            "error": f"Tool execution failed: {error}"
        })