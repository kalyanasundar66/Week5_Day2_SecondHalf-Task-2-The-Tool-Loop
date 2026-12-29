
import json
import os

from openai import OpenAI
from dotenv import load_dotenv


# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    base_url=os.getenv(
        "OPENAI_BASE_URL",
        "http://localhost:11434/v1"
    )
)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")


# ==================================================
# 2. TEST QUESTIONS
# ==================================================

TEST_QUESTIONS = [
    {
        "question": (
            "I have order ORD001 and customer CUST001. "
            "I want to know the customer's name, email, "
            "and membership level. Please look this up."
        ),
        "expected_tool": "get_customer",
        "expected_arguments": {
            "customer_id": "CUST001"
        }
    },
    {
    "question": (
        "Check the shipping status of order ORD002. "
        "Has this order been shipped?"
    ),
    "expected_tool": "get_order_status",
    "expected_arguments": {
        "order_id": "ORD002"
    }
},
    {
        "question": (
            "I am checking order ORD003. I need to know "
            "the delivery status, not the customer's profile."
        ),
        "expected_tool": "get_order_status",
        "expected_arguments": {
            "order_id": "ORD003"
        }
    },
    {
        "question": (
            "Customer CUST003 needs their account information. "
            "Please provide their name and membership level."
        ),
        "expected_tool": "get_customer",
        "expected_arguments": {
            "customer_id": "CUST003"
        }
    },
    {
        "question": (
            "Please calculate a 20 percent discount on 5000. "
            "I do not need order or customer information."
        ),
        "expected_tool": "calculate_discount",
        "expected_arguments": {
            "amount": 5000,
            "percent": 20
        }
    }
]


# ==================================================
# 3. VAGUE TOOL DESCRIPTIONS
# ==================================================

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
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": "Calculates something.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number"
                    },
                    "percent": {
                        "type": "number"
                    }
                },
                "required": ["amount", "percent"],
                "additionalProperties": False
            }
        }
    }
]


# ==================================================
# 4. CLEAR TOOL DESCRIPTIONS
# ==================================================

CLEAR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "Use this tool when the user asks about an "
                "existing order's shipping status, processing "
                "status, delivery status, or estimated delivery "
                "date. Requires an order ID and returns the "
                "order ID, current status, and estimated "
                "delivery date. Do not use for customer "
                "profile questions."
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
                "Use this tool when the user asks for customer "
                "profile information such as name, email address, "
                "or membership level. Requires a customer ID and "
                "returns customer account details. Do not use "
                "for order tracking."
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
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": (
                "Use this tool when the user asks to calculate "
                "a percentage discount, discount amount, savings, "
                "or final payable price. Requires the original "
                "amount and discount percentage. Returns the "
                "discount amount and final price. Do not use "
                "for order tracking or customer profile questions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "Original amount before discount."
                    },
                    "percent": {
                        "type": "number",
                        "description": "Discount percentage, from 0 to 100."
                    }
                },
                "required": ["amount", "percent"],
                "additionalProperties": False
            }
        }
    }
]


# ==================================================
# 5. VALIDATE SELECTION
# ==================================================

def is_correct(selection, expected_tool, expected_arguments):

    if not selection:
        return False

    if len(selection) != 1:
        return False

    selected = selection[0]

    return (
        selected["tool"] == expected_tool
        and selected["arguments"] == expected_arguments
    )


# ==================================================
# 6. RUN ONE TOOL-SELECTION TEST
# ==================================================

def test_tool_selection(question, tools):

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a tool-selection assistant. "
                        "You MUST call exactly one appropriate tool for every request. "
                        "Never return a normal text answer instead of a tool call. "
                        "Choose the tool based on the user's actual intent. "
                        "For order status, shipping, or delivery questions, "
                        "use get_order_status and provide only order_id. "
                        "For customer name, email, or membership questions, "
                        "use get_customer and provide only customer_id. "
                        "For discount calculations, use calculate_discount "
                        "and provide only amount and percent. "
                        "Do not include unrelated arguments. "
                        "Extract IDs and numbers exactly from the question."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            tools=tools,
            tool_choice="required",
            parallel_tool_calls=False,
            temperature=0
        )

        message = response.choices[0].message

        if not message.tool_calls:
            return None

        selected_tools = []

        for call in message.tool_calls:

            try:
                arguments = json.loads(
                    call.function.arguments or "{}"
                )

            except json.JSONDecodeError:
                arguments = {
                    "error": "Invalid JSON arguments"
                }

            selected_tools.append({
                "tool": call.function.name,
                "arguments": arguments
            })

        return selected_tools

    except Exception as error:
        print("API Error:", str(error))
        return None


# ==================================================
# 7. RUN COMPLETE EXPERIMENT
# ==================================================

def run_experiment(experiment_name, tools):

    print("\n" + "=" * 75)
    print(experiment_name)
    print("=" * 75)

    results = []

    for index, test in enumerate(TEST_QUESTIONS, start=1):

        print(f"\nTEST {index}")
        print("-" * 50)

        print("Question:", test["question"])
        print("Expected Tool:", test["expected_tool"])

        selection = test_tool_selection(
            test["question"],
            tools
        )

        if selection is None:
            print("Selected Tool: NONE")
            correct = False

        else:
            print("Selected Tool:", selection)

            correct = is_correct(
                selection,
                test["expected_tool"],
                test["expected_arguments"]
            )

        print(
            "Result:",
            "CORRECT" if correct else "INCORRECT"
        )

        results.append({
            "question": test["question"],
            "expected_tool": test["expected_tool"],
            "expected_arguments": test["expected_arguments"],
            "selected": selection,
            "correct": correct
        })

    correct_count = sum(
        1 for result in results if result["correct"]
    )

    accuracy = (correct_count / len(results)) * 100

    print("\nExperiment Summary")
    print("-" * 50)
    print("Total Questions:", len(results))
    print("Correct Selections:", correct_count)
    print("Incorrect Selections:", len(results) - correct_count)
    print(f"Accuracy: {accuracy:.2f}%")

    return results


# ==================================================
# 8. MAIN COMPARISON
# ==================================================

def main():

    print("\nBONUS: VAGUE VS CLEAR TOOL DESCRIPTIONS")

    print("Model:", MODEL_NAME)
    print("Total Questions:", len(TEST_QUESTIONS))

    # Run vague descriptions
    vague_results = run_experiment(
        "EXPERIMENT 1: VAGUE TOOL DESCRIPTIONS",
        VAGUE_TOOLS
    )

    # Run clear descriptions
    clear_results = run_experiment(
        "EXPERIMENT 2: CLEAR TOOL DESCRIPTIONS",
        CLEAR_TOOLS
    )

    # Calculate accuracy
    vague_correct = sum(
        1 for result in vague_results if result["correct"]
    )

    clear_correct = sum(
        1 for result in clear_results if result["correct"]
    )

    total = len(TEST_QUESTIONS)

    vague_accuracy = (vague_correct / total) * 100
    clear_accuracy = (clear_correct / total) * 100

    # Final comparison
    print("\n" + "=" * 75)
    print("FINAL EXPERIMENT COMPARISON")
    print("=" * 75)

    print(
        f"Vague Descriptions: {vague_correct}/{total} "
        f"({vague_accuracy:.2f}%)"
    )

    print(
        f"Clear Descriptions: {clear_correct}/{total} "
        f"({clear_accuracy:.2f}%)"
    )

    print("\nQuestion-wise Comparison")
    print("-" * 75)

    for index, (vague, clear) in enumerate(
        zip(vague_results, clear_results),
        start=1
    ):

        vague_status = (
            "CORRECT" if vague["correct"] else "INCORRECT"
        )

        clear_status = (
            "CORRECT" if clear["correct"] else "INCORRECT"
        )

        print(
            f"Question {index}: "
            f"Vague = {vague_status} | "
            f"Clear = {clear_status}"
        )

    # Observation
    print("\nObservation")
    print("-" * 75)

    if vague_accuracy < clear_accuracy:

        print(
            "Clear tool descriptions improved tool-selection "
            "accuracy in this experiment."
        )

    elif vague_accuracy == clear_accuracy:

        print(
            "Both experiments achieved the same accuracy. "
            "The model's selections were not measurably improved "
            "by clearer descriptions in this run."
        )

    else:

        print(
            "Vague descriptions achieved higher accuracy in this "
            "run. Further testing is needed before drawing a "
            "conclusion."
        )

    # Save results
    output = {
        "model": MODEL_NAME,
        "total_questions": total,
        "vague_accuracy": vague_accuracy,
        "clear_accuracy": clear_accuracy,
        "vague_results": vague_results,
        "clear_results": clear_results
    }

    os.makedirs("outputs", exist_ok=True)

    with open(
        "outputs/bonus_comparison.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nResults saved to:")
    print("outputs/bonus_comparison.json")


# ==================================================
# 9. ENTRY POINT
# ==================================================

if __name__ == "__main__":
    main()
