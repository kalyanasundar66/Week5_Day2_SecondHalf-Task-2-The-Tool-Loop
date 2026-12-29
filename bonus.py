import json

from openai import OpenAI
from dotenv import load_dotenv

import os


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv(
        "OPENAI_BASE_URL",
        "http://localhost:11434/v1"
    )
)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")


VAGUE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Gets information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"}
                },
                "required": ["order_id"]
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
                    "customer_id": {"type": "string"}
                },
                "required": ["customer_id"]
            }
        }
    }
]


CLEAR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "Use only to retrieve shipping, delivery, or "
                "processing status for an existing order. "
                "Requires an order ID and returns order status "
                "and estimated delivery date."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": (
                "Use only to retrieve customer profile information "
                "such as name, email and membership. Requires a "
                "customer ID and returns customer account details."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"}
                },
                "required": ["customer_id"]
            }
        }
    }
]


def test_tool_description(tools, question):

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "Select the most appropriate tool for the user's "
                    "request. Do not invent IDs or arguments."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
        tools=tools,
        tool_choice="required"
    )

    message = response.choices[0].message

    if message.tool_calls:
        for call in message.tool_calls:
            print("Selected Tool:", call.function.name)
            print(
                "Arguments:",
                json.dumps(
                    json.loads(call.function.arguments or "{}"),
                    indent=2
                )
            )
    else:
        print("No tool selected.")
        print("Response:", message.content)


def main():

    question = (
        "Please check the delivery status of order ORD001."
    )

    print("\n========== VAGUE TOOL DESCRIPTIONS ==========")
    test_tool_description(VAGUE_TOOLS, question)

    print("\n========== CLEAR TOOL DESCRIPTIONS ==========")
    test_tool_description(CLEAR_TOOLS, question)


if __name__ == "__main__":
    main()