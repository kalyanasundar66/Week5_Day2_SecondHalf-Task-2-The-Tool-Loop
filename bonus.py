
import json
import os
import time

from openai import OpenAI
from dotenv import load_dotenv


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    base_url=os.getenv(
        "OPENAI_BASE_URL",
        "http://localhost:11434/v1"
    )
)

MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:3b")

TOTAL_TRIALS = 5
TEMPERATURE = 0.5

OUTPUT_FILE = "outputs/bonus_comparison_20q.json"


# ==========================================================
# 2. TEST QUESTIONS - 20 QUESTIONS
# ==========================================================

TEST_QUESTIONS = [

    # ------------------------------------------------------
    # ORDER STATUS - 7 QUESTIONS
    # ------------------------------------------------------

    {
        "id": 1,
        "category": "order",
        "question": "Please check the delivery status of order ORD001.",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD001"}
    },
    {
        "id": 2,
        "category": "order",
        "question": "Has order ORD002 been shipped?",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD002"}
    },
    {
        "id": 3,
        "category": "order",
        "question": "Find out whether order ORD003 has been delivered.",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD003"}
    },
    {
        "id": 4,
        "category": "order",
        "question": "I need the current processing status for ORD004.",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD004"}
    },
    {
        "id": 5,
        "category": "order",
        "question": "Where is my package? The order number is ORD005.",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD005"}
    },
    {
        "id": 6,
        "category": "order",
        "question": "Can you track order ORD006 and tell me its status?",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD006"}
    },
    {
        "id": 7,
        "category": "order",
        "question": "When should order ORD007 arrive?",
        "expected_tool": "lookup_a",
        "expected_arguments": {"input_a": "ORD007"}
    },

    # ------------------------------------------------------
    # CUSTOMER INFORMATION - 7 QUESTIONS
    # ------------------------------------------------------

    {
        "id": 8,
        "category": "customer",
        "question": "Find the profile information for customer CUST001.",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST001"}
    },
    {
        "id": 9,
        "category": "customer",
        "question": "What is the email address of customer CUST002?",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST002"}
    },
    {
        "id": 10,
        "category": "customer",
        "question": "Please check the membership level of CUST003.",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST003"}
    },
    {
        "id": 11,
        "category": "customer",
        "question": "I need the name and account details for CUST004.",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST004"}
    },
    {
        "id": 12,
        "category": "customer",
        "question": "Look up customer CUST005 and show their profile.",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST005"}
    },
    {
        "id": 13,
        "category": "customer",
        "question": "Is CUST006 a Silver, Gold, or Platinum member?",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST006"}
    },
    {
        "id": 14,
        "category": "customer",
        "question": "Retrieve the contact information for CUST007.",
        "expected_tool": "lookup_b",
        "expected_arguments": {"input_b": "CUST007"}
    },

    # ------------------------------------------------------
    # DISCOUNT CALCULATIONS - 6 QUESTIONS
    # ------------------------------------------------------

    {
        "id": 15,
        "category": "discount",
        "question": "Calculate a 10 percent discount on 1000.",
        "expected_tool": "lookup_c",
        "expected_arguments": {
            "input_c": 1000,
            "input_d": 10
        }
    },
    {
        "id": 16,
        "category": "discount",
        "question": "What is the final price after a 20% discount on 5000?",
        "expected_tool": "lookup_c",
        "expected_arguments": {
            "input_c": 5000,
            "input_d": 20
        }
    },
    {
        "id": 17,
        "category": "discount",
        "question": "Find the savings when 15 percent is deducted from 2000.",
        "expected_tool": "lookup_c",
        "expected_arguments": {
            "input_c": 2000,
            "input_d": 15
        }
    },
    {
        "id": 18,
        "category": "discount",
        "question": "Apply a 25 percent discount to an amount of 800.",
        "expected_tool": "lookup_c",
        "expected_arguments": {
            "input_c": 800,
            "input_d": 25
        }
    },
    {
        "id": 19,
        "category": "discount",
        "question": "How much do I save with a 5% discount on 12000?",
        "expected_tool": "lookup_c",
        "expected_arguments": {
            "input_c": 12000,
            "input_d": 5
        }
    },
    {
        "id": 20,
        "category": "discount",
        "question": "Calculate the discount amount and final price for 7500 with a 30 percent discount.",
        "expected_tool": "lookup_c",
        "expected_arguments": {
            "input_c": 7500,
            "input_d": 30
        }
    }
]


# ==========================================================
# 3. CREATE TOOL SCHEMAS
# ==========================================================

def create_tools(use_clear_descriptions):

    if use_clear_descriptions:

        descriptions = {
            "lookup_a": (
                "Use this tool when the user asks about an existing "
                "order's shipping status, processing status, delivery "
                "status, tracking information, or estimated arrival. "
                "Provide the order ID in input_a. Returns the order's "
                "current status and delivery information. Do not use "
                "for customer profile or discount questions."
            ),

            "lookup_b": (
                "Use this tool when the user asks for customer profile "
                "information, including customer name, email address, "
                "contact information, or membership level. Provide the "
                "customer ID in input_b. Returns customer account "
                "information. Do not use for order tracking or discounts."
            ),

            "lookup_c": (
                "Use this tool when the user asks to calculate a "
                "percentage discount, savings, discount amount, or "
                "final payable price. Provide the original amount "
                "in input_c and the discount percentage in input_d. "
                "Returns the discount calculation. Do not use for "
                "order tracking or customer profiles."
            )
        }

    else:

        descriptions = {
            "lookup_a": "Performs an operation.",
            "lookup_b": "Gets information.",
            "lookup_c": "Processes values."
        }

    # The parameter schemas are IDENTICAL in both conditions.
    # Only the function descriptions change.

    return [
        {
            "type": "function",
            "function": {
                "name": "lookup_a",
                "description": descriptions["lookup_a"],
                "parameters": {
                    "type": "object",
                    "properties": {
                        "input_a": {
                            "type": "string"
                        }
                    },
                    "required": ["input_a"],
                    "additionalProperties": False
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "lookup_b",
                "description": descriptions["lookup_b"],
                "parameters": {
                    "type": "object",
                    "properties": {
                        "input_b": {
                            "type": "string"
                        }
                    },
                    "required": ["input_b"],
                    "additionalProperties": False
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "lookup_c",
                "description": descriptions["lookup_c"],
                "parameters": {
                    "type": "object",
                    "properties": {
                        "input_c": {
                            "type": "number"
                        },
                        "input_d": {
                            "type": "number"
                        }
                    },
                    "required": ["input_c", "input_d"],
                    "additionalProperties": False
                }
            }
        }
    ]


# ==========================================================
# 4. NORMALIZE ARGUMENTS
# ==========================================================

def normalize_arguments(arguments):

    normalized = {}

    if not isinstance(arguments, dict):
        return {}

    for key, value in arguments.items():

        # Handle nested values returned by some local models.
        if isinstance(value, dict) and "value" in value:
            value = value["value"]

        normalized[key] = value

    return normalized


# ==========================================================
# 5. CHECK TOOL SELECTION
# ==========================================================

def is_correct(selection, expected_tool, expected_arguments):

    if not selection or len(selection) != 1:
        return False

    selected = selection[0]

    if selected["tool"] != expected_tool:
        return False

    actual_arguments = selected["arguments"]

    if set(actual_arguments.keys()) != set(expected_arguments.keys()):
        return False

    for key, expected_value in expected_arguments.items():

        actual_value = actual_arguments.get(key)

        # Prevent booleans from being accepted as numbers.
        if isinstance(expected_value, (int, float)):
            if isinstance(actual_value, bool):
                return False

            if not isinstance(actual_value, (int, float)):
                return False

            if actual_value != expected_value:
                return False

        else:
            if actual_value != expected_value:
                return False

    return True


# ==========================================================
# 6. CALL MODEL
# ==========================================================

def test_tool_selection(question, tools):

    try:

        response = client.chat.completions.create(
            model=MODEL_NAME,

           messages=[
    {
        "role": "system",
        "content": (
            "You are an accurate tool-calling assistant. "
            "Read the user's request carefully and identify "
            "the operation required to fulfil it. "
            "Consider the purpose of each available function, "
            "not just individual words in the request. "
            "Select the single most relevant available function. "
            "Extract the required information from the user's "
            "message and provide arguments using the exact "
            "parameter names and data types specified in the schema. "
            "For numeric parameters, return numbers rather than strings. "
            "Do not add unnecessary arguments. "
            "Do not invent missing values. "
            "Return exactly one appropriate tool call."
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
            temperature=TEMPERATURE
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

                arguments = normalize_arguments(arguments)

            except (json.JSONDecodeError, TypeError):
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


# ==========================================================
# 7. RUN ONE EXPERIMENT
# ==========================================================

def run_experiment(experiment_name, tools):

    print("\n" + "=" * 75)
    print(experiment_name)
    print("=" * 75)

    all_trials = []

    for trial_number in range(1, TOTAL_TRIALS + 1):

        print(f"\nTRIAL {trial_number}/{TOTAL_TRIALS}")
        print("-" * 75)

        trial_results = []

        for test in TEST_QUESTIONS:

            selection = test_tool_selection(
                test["question"],
                tools
            )

            correct = is_correct(
                selection,
                test["expected_tool"],
                test["expected_arguments"]
            )

            result = {
                "question_id": test["id"],
                "category": test["category"],
                "question": test["question"],
                "expected_tool": test["expected_tool"],
                "expected_arguments": test["expected_arguments"],
                "selected": selection,
                "correct": correct
            }

            trial_results.append(result)

            status = "CORRECT" if correct else "INCORRECT"

            print(
                f"Q{test['id']:02d} | "
                f"{test['category']:10s} | {status}"
            )

        correct_count = sum(
            1 for item in trial_results if item["correct"]
        )

        accuracy = (
            correct_count / len(TEST_QUESTIONS)
        ) * 100

        print(
            f"Trial {trial_number} Accuracy: "
            f"{correct_count}/{len(TEST_QUESTIONS)} "
            f"({accuracy:.2f}%)"
        )

        all_trials.append({
            "trial": trial_number,
            "correct": correct_count,
            "total": len(TEST_QUESTIONS),
            "accuracy": accuracy,
            "results": trial_results
        })

    # Aggregate results across all trials.
    total_correct = sum(
        trial["correct"] for trial in all_trials
    )

    total_questions = (
        len(TEST_QUESTIONS) * TOTAL_TRIALS
    )

    overall_accuracy = (
        total_correct / total_questions
    ) * 100

    print("\nExperiment Summary")
    print("-" * 75)

    for trial in all_trials:
        print(
            f"Trial {trial['trial']}: "
            f"{trial['correct']}/{trial['total']} "
            f"({trial['accuracy']:.2f}%)"
        )

    print(
        f"\nOverall: {total_correct}/{total_questions} "
        f"({overall_accuracy:.2f}%)"
    )

    return {
        "total_correct": total_correct,
        "total_questions": total_questions,
        "accuracy": overall_accuracy,
        "trials": all_trials
    }


# ==========================================================
# 8. CATEGORY-WISE ANALYSIS
# ==========================================================

def category_analysis(experiment_results):

    categories = ["order", "customer", "discount"]

    analysis = {}

    for category in categories:

        correct = 0
        total = 0

        for trial in experiment_results["trials"]:

            for result in trial["results"]:

                if result["category"] == category:

                    total += 1

                    if result["correct"]:
                        correct += 1

        accuracy = (
            (correct / total) * 100
            if total else 0
        )

        analysis[category] = {
            "correct": correct,
            "total": total,
            "accuracy": accuracy
        }

    return analysis


# ==========================================================
# 9. MAIN COMPARISON
# ==========================================================

def main():

    print("\n" + "=" * 75)
    print("CONTROLLED TOOL DESCRIPTION EXPERIMENT")
    print("=" * 75)

    print("Model:", MODEL_NAME)
    print("Questions:", len(TEST_QUESTIONS))
    print("Trials:", TOTAL_TRIALS)
    print("Temperature:", TEMPERATURE)
    print(
        "Total calls:",
        len(TEST_QUESTIONS) * TOTAL_TRIALS * 2
    )

    # Build both tool conditions.
    vague_tools = create_tools(False)
    clear_tools = create_tools(True)

    # Experiment 1.
    vague_results = run_experiment(
        "EXPERIMENT 1: VAGUE DESCRIPTIONS",
        vague_tools
    )

    # Experiment 2.
    clear_results = run_experiment(
        "EXPERIMENT 2: CLEAR DESCRIPTIONS",
        clear_tools
    )

    # Category-wise analysis.
    vague_categories = category_analysis(vague_results)
    clear_categories = category_analysis(clear_results)

    # Final comparison.
    print("\n" + "=" * 75)
    print("FINAL COMPARISON")
    print("=" * 75)

    print(
        f"Vague Descriptions: "
        f"{vague_results['accuracy']:.2f}%"
    )

    print(
        f"Clear Descriptions: "
        f"{clear_results['accuracy']:.2f}%"
    )

    improvement = (
        clear_results["accuracy"]
        - vague_results["accuracy"]
    )

    print(
        f"Accuracy Difference: {improvement:+.2f} "
        "percentage points"
    )

    print("\nCategory-wise Comparison")
    print("-" * 75)

    for category in ["order", "customer", "discount"]:

        vague = vague_categories[category]
        clear = clear_categories[category]

        print(f"\nCategory: {category.upper()}")

        print(
            f"Vague: {vague['correct']}/{vague['total']} "
            f"({vague['accuracy']:.2f}%)"
        )

        print(
            f"Clear: {clear['correct']}/{clear['total']} "
            f"({clear['accuracy']:.2f}%)"
        )

    print("\nObservation")
    print("-" * 75)

    if improvement > 0:

        print(
            "Clear descriptions achieved higher accuracy "
            "than vague descriptions in this experiment."
        )

    elif improvement < 0:

        print(
            "Vague descriptions achieved higher accuracy "
            "in this experiment. Further investigation is needed."
        )

    else:

        print(
            "Both conditions achieved equal accuracy "
            "in this experiment."
        )

    # Save results.
    output = {
        "model": MODEL_NAME,
        "temperature": TEMPERATURE,
        "total_questions_per_trial": len(TEST_QUESTIONS),
        "total_trials": TOTAL_TRIALS,
        "total_calls_per_condition": (
            len(TEST_QUESTIONS) * TOTAL_TRIALS
        ),
        "experiment_design": {
            "neutral_tool_names": True,
            "neutral_argument_names": True,
            "same_system_prompt": True,
            "same_parameter_schemas": True,
            "only_function_descriptions_changed": True,
            "tool_choice": "required",
            "parallel_tool_calls": False
        },
        "vague": vague_results,
        "clear": clear_results,
        "vague_categories": vague_categories,
        "clear_categories": clear_categories,
        "accuracy_difference_percentage_points": improvement
    }

    os.makedirs("outputs", exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nResults saved successfully:")
    print(OUTPUT_FILE)


# ==========================================================
# 10. ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()
