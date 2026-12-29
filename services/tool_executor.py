
import json

from tools.tool_functions import (
    get_order_status,
    get_customer,
    calculate_discount
)


# Register available tool functions
TOOL_FUNCTIONS = {
    "get_order_status": get_order_status,
    "get_customer": get_customer,
    "calculate_discount": calculate_discount
}


def execute_tool(tool_name: str, arguments: dict) -> str:
    """
    Execute a registered tool by name.

    Args:
        tool_name: Name of the tool to execute.
        arguments: Dictionary containing tool arguments.

    Returns:
        JSON string containing the tool result or an error.
    """

    # Validate tool name
    if not isinstance(tool_name, str) or not tool_name.strip():
        return json.dumps({
            "error": "Tool name must be a non-empty string."
        })

    tool_name = tool_name.strip()

    # Check whether the tool exists
    if tool_name not in TOOL_FUNCTIONS:
        return json.dumps({
            "error": f"Unknown tool: {tool_name}"
        })

    # Validate arguments
    if not isinstance(arguments, dict):
        return json.dumps({
            "error": "Tool arguments must be provided as a dictionary."
        })

    try:
        function = TOOL_FUNCTIONS[tool_name]

        # Execute the selected tool
        result = function(**arguments)

        # Return result as formatted JSON
        return json.dumps(result, indent=2)

    except (TypeError, ValueError) as error:
        return json.dumps({
            "error": str(error)
        })

    except Exception as error:
        return json.dumps({
            "error": f"Tool execution failed: {error}"
        })
