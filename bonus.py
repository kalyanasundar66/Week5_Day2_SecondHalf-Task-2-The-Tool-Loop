import json
import os

from openai import OpenAI
from dotenv import load_dotenv


# Load environment variables.
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv(
        "OPENAI_BASE_URL",
        "http://localhost:11434/v1"
    )
)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")


QUESTION = (
    "Can you look up CUST001 and tell me the customer's "
    "name, email address, and membership level?"
)

EXPECTED_TOOL = "get_customer"
EXPECTED_ARGUMENT = {
    "customer_id": "CUST001"
}


# --------------------------------------------------
# Experiment 1: Vague Tool Descriptions
# --------------------------------------------------

VAGUE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Gets information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string"
                    }
                },
                "required": ["order_id"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Gets information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string"
                    }
                },
                "required": ["customer_id"],
                "additionalProperties": False
            }
        }
    }
]


# --------------------------------------------------
# Experiment 2: Clear Tool Descriptions
# --------------------------------------------------

CLEAR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "Use this tool only when the user asks about "
                "an existing order's shipping, processing, "
                "delivery status, or estimated delivery date. "
                "Requires an order ID and returns the order ID, "
                "current status, and estimated delivery date. "
                "Do not use for customer profile questions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID, such as ORD001."
                    }
                },
                "required": ["order_id"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": (
                "Use this tool only when the user asks for "
                "customer profile information such as name, "
                "email, or membership level. Requires a customer "
                "ID and returns customer account details. "
                "Do not use for order tracking."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer ID, such as CUST001."
                    }
                },
                "required": ["customer_id"],
                "additionalProperties": False
            }
        }
    }
]


# --------------------------------------------------
# Run Tool Selection Experiment
# --------------------------------------------------

def test_tool_description(experiment_name, tools):

    print("\n" + "=" * 65)
    print(experiment_name)
    print("=" * 65)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "Select the most appropriate tool for the "
                    "user's request. Use the correct tool and "
                    "provide its required arguments. "
                    "Do not invent IDs or arguments."
                )
            },
            {
                "role": "user",
                "content": QUESTION
            }
        ],
        tools=tools,
        tool_choice="required",
        temperature=0
    )

    message = response.choices[0].message

    if not message.tool_calls:
        print("No tool was selected.")
        return None

    selected_tools = []

    for call in message.tool_calls:

        tool_name = call.function.name

        try:
            arguments = json.loads(
                call.function.arguments or "{}"
            )

        except json.JSONDecodeError:
            arguments = {
                "error": "Invalid JSON arguments"
            }

        selected_tools.append({
            "tool": tool_name,
            "arguments": arguments
        })

        print("Selected Tool:", tool_name)
        print(
            "Arguments:",
            json.dumps(arguments, indent=4)
        )

    return selected_tools


# --------------------------------------------------
# Compare Results
# --------------------------------------------------

def main():

    print("\nBONUS: VAGUE VS CLEAR TOOL DESCRIPTIONS")

    print("\nUser Question:")
    print(QUESTION)

    print("\nExpected Correct Tool:", EXPECTED_TOOL)

    # Experiment 1.
    vague_selection = test_tool_description(
        "EXPERIMENT 1: VAGUE TOOL DESCRIPTIONS",
        VAGUE_TOOLS
    )

    # Experiment 2.
    clear_selection = test_tool_description(
        "EXPERIMENT 2: CLEAR TOOL DESCRIPTIONS",
        CLEAR_TOOLS
    )

    print("\n" + "=" * 65)
    print("EXPERIMENT COMPARISON")
    print("=" * 65)

    def is_correct(selection):

        if not selection or len(selection) != 1:
            return False

        return (
            selection[0]["tool"] == EXPECTED_TOOL
            and selection[0]["arguments"] == EXPECTED_ARGUMENT
        )

    if vague_selection is None:
        print("Vague Description: NO TOOL SELECTED")
    else:
        print("Vague Description:", vague_selection)
        print(
            "Vague Result:",
            "CORRECT" if is_correct(vague_selection)
            else "INCORRECT"
        )

    if clear_selection is None:
        print("Clear Description: NO TOOL SELECTED")
    else:
        print("Clear Description:", clear_selection)
        print(
            "Clear Result:",
            "CORRECT" if is_correct(clear_selection)
            else "INCORRECT"
        )

    print("\nObservation:")

    if vague_selection is None and is_correct(clear_selection):
        print(
            "The vague descriptions did not produce a tool call, "
            "while the clear descriptions resulted in the correct "
            "tool selection."
        )

    elif (
        vague_selection is not None
        and not is_correct(vague_selection)
        and is_correct(clear_selection)
    ):
        print(
            "The vague descriptions resulted in an incorrect "
            "tool selection, while the clear descriptions helped "
            "the model select the correct tool."
        )

    elif is_correct(vague_selection) and is_correct(clear_selection):
        print(
            "The model selected the correct tool in both experiments. "
            "The vague descriptions did not cause a wrong selection "
            "in this run."
        )

    else:
        print(
            "The experiment was inconclusive. Review the tool "
            "selection results."
        )


if __name__ == "__main__":
    main()