
import json
import os

from tool_loop import (
    run_tool_loop,
    print_conversation
)


QUESTIONS = [
    "What is the current status of order ORD001?",

    "Find customer details for CUST002, "
    "including name, email and membership.",

    "Calculate a 20% discount on an amount of 5000.",

    "What is the status of order ORD003 and "
    "what is the membership level of customer CUST003?",

    "Explain what a percentage discount means with a simple example."
]


def main():

    all_conversations = []

    successful = 0
    failed = 0

    os.makedirs("outputs", exist_ok=True)

    for index, question in enumerate(QUESTIONS, start=1):

        print("\n" + "#" * 80)
        print(f"TEST QUESTION {index}")
        print("#" * 80)

        print(f"\nUser: {question}")

        try:
            messages = run_tool_loop(question)

            print_conversation(messages)

            all_conversations.append({
                "question": question,
                "messages": messages,
                "status": "SUCCESS"
            })

            successful += 1

        except Exception as error:

            print(f"\nError: {error}")

            all_conversations.append({
                "question": question,
                "error": str(error),
                "status": "FAILED"
            })

            failed += 1

    # Save all conversation results.
    with open(
        "outputs/conversations.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_conversations,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Display final execution summary.
    print("\n" + "=" * 80)
    print("FINAL EXECUTION SUMMARY")
    print("=" * 80)

    print(f"Total Questions: {len(QUESTIONS)}")
    print(f"Successful Questions: {successful}")
    print(f"Failed Questions: {failed}")

    if failed == 0:
        print("\nOverall Result: ALL FIVE QUESTIONS PASSED")
    else:
        print("\nOverall Result: SOME QUESTIONS FAILED")

    print("\nConversation saved to outputs/conversations.json")
    print("=" * 80)


if __name__ == "__main__":
    main()
