
import json
import os

from openai import OpenAI
from dotenv import load_dotenv

from config.tool_schemas import TOOLS
from services.tool_executor import execute_tool


# Load environment variables.
load_dotenv()

MAX_TOOL_ROUNDS = int(os.getenv("MAX_TOOL_ROUNDS", "5"))

if MAX_TOOL_ROUNDS < 1:
    raise ValueError("MAX_TOOL_ROUNDS must be at least 1.")


# Initialize OpenAI-compatible client.
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv(
        "OPENAI_BASE_URL",
        "http://localhost:11434/v1"
    )
)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")


SYSTEM_PROMPT = """
You are a helpful e-commerce customer support assistant.

You can use the following tools:

1. get_order_status:
   Retrieve order delivery and shipping information.

2. get_customer:
   Retrieve customer profile information.

3. calculate_discount:
   Calculate a percentage-based discount and final price.

Instructions:
- Use tools whenever the user requests information that requires them.
- Select the correct tool based on the user's intent.
- Never invent tool results.
- Ask for missing required information instead of guessing.
- For general knowledge questions, answer without using tools.
- After receiving tool results, explain them clearly.
"""


def get_response_message(response):
    """
    Safely extract the assistant message from an API response.

    Raises:
        ValueError: If the response has no usable choices.
    """

    if not response or not response.choices:
        raise ValueError("The LLM returned an empty response.")

    return response.choices[0].message


def get_valid_answer(content):
    """
    Validate assistant response content.

    Returns:
        Non-empty response text.

    Raises:
        ValueError: If the assistant response is empty.
    """

    if not isinstance(content, str) or not content.strip():
        raise ValueError("The LLM returned an empty assistant response.")

    return content.strip()


def run_tool_loop(question: str, print_messages: bool = True) -> list:
    """
    Reusable LLM tool-calling loop.

    Executes a maximum of MAX_TOOL_ROUNDS tool rounds.
    If the maximum is reached, makes one final LLM call
    with tool calling disabled.

    Returns the complete conversation message list.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": question.strip()
        }
    ]

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        if print_messages:
            print(f"\n--- LLM Call: Round {round_number} ---")

        # Call the LLM.
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        assistant_message = get_response_message(response)

        assistant_entry = {
            "role": "assistant",
            "content": assistant_message.content
        }

        if assistant_message.tool_calls:
            assistant_entry["tool_calls"] = [
                tool_call.model_dump(exclude_none=True)
                for tool_call in assistant_message.tool_calls
            ]

        messages.append(assistant_entry)

        # Stop when the model returns normal text.
        if not assistant_message.tool_calls:

            try:
                final_answer = get_valid_answer(
                    assistant_message.content
                )
            except ValueError as error:
                if print_messages:
                    print(f"\nAssistant response error: {error}")
                raise

            # Store cleaned final answer.
            messages[-1]["content"] = final_answer

            if print_messages:
                print("\nAssistant Final Answer:")
                print(final_answer)

            break

        # Execute all requested tool calls in this round.
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments or "{}"
                )

                if print_messages:
                    print(f"\nExecuting Tool: {tool_name}")
                    print(f"Arguments: {arguments}")

                result = execute_tool(
                    tool_name,
                    arguments
                )

            except json.JSONDecodeError:
                result = json.dumps({
                    "error": "Invalid JSON tool arguments."
                })

            except Exception as error:
                result = json.dumps({
                    "error": f"Unexpected tool execution error: {error}"
                })

            # Append the tool result to the conversation.
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": result
            })

            if print_messages:
                print(f"Tool Result: {result}")

        # If maximum tool rounds are reached,
        # make one final LLM call without tools.
        if round_number == MAX_TOOL_ROUNDS:

            if print_messages:
                print("\nMaximum tool rounds reached.")
                print(
                    "Generating final response from available tool results..."
                )

            final_response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tool_choice="none"
            )

            final_message = get_response_message(final_response)

            final_answer = get_valid_answer(
                final_message.content
            )

            messages.append({
                "role": "assistant",
                "content": final_answer
            })

            if print_messages:
                print("\nAssistant Final Answer:")
                print(final_answer)

    return messages


def print_conversation(messages: list):
    """
    Print the complete conversation message list.
    """

    print("\n" + "=" * 70)
    print("FULL CONVERSATION MESSAGE LIST")
    print("=" * 70)

    for index, message in enumerate(messages, start=1):

        print(f"\nMESSAGE {index}")
        print("-" * 50)

        print(
            json.dumps(
                message,
                indent=4,
                ensure_ascii=False
            )
        )
