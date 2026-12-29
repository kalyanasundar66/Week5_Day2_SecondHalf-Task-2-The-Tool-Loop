# Week 5 – Day 2 – Second Half
# Task 2: The Tool Loop

## Project Overview

This project demonstrates how to implement a reusable LLM Tool Calling Loop using Python, the OpenAI-compatible API, and Ollama.

The application allows an LLM to identify when an external tool is required, execute the appropriate Python function, receive the tool result, and generate a final response.

The tool loop continues until the model returns a normal text response or the maximum of 5 tool execution rounds is reached.

When the maximum tool execution rounds are reached, the application makes one final LLM call with tool calling disabled so the model can generate a response using the available tool results.

## Objectives

- Create three Python tools.
- Define tool schemas with specific descriptions.
- Implement a reusable LLM tool-calling loop.
- Execute tool calls requested by the LLM.
- Append tool results to the conversation message list.
- Call the LLM again after tool execution.
- Stop when the model returns a normal text response.
- Limit tool execution to a maximum of 5 rounds.
- Generate a final response after reaching the maximum tool rounds.
- Support multiple tool calls in a single round.
- Test five different user questions.
- Include one question that does not require a tool.
- Print the complete conversation message list.
- Compare vague versus clear tool descriptions.
- Handle invalid tool arguments and unexpected execution errors.
- Validate user inputs.
- Test maximum-round handling using Pytest.

## Technologies Used

- Python 3.14.10
- OpenAI Python SDK
- Ollama
- Qwen2.5:3b
- python-dotenv
- Pytest 9.2.0
- JSON

## Project Structure

```text
The Tool Loop/
│
├── tools/
│   ├── __init__.py
│   └── tool_functions.py
│
├── config/
│   ├── __init__.py
│   └── tool_schemas.py
│
├── services/
│   ├── __init__.py
│   └── tool_executor.py
│
├── tests/
│   ├── __init__.py
│   └── test_tool_loop.py
│
├── outputs/
│   ├── .gitkeep
│   ├── conversations.json
│   ├── bonus_comparison.json
│   └── bonus_comparison_20q.json
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── main.py
├── tool_loop.py
├── bonus.py
└── README.md
```

**Note:** `.env` is a local configuration file and is excluded from Git tracking. Create it locally using `.env.example`. Do not upload API keys or secrets.

## Tools Implemented

### 1. get_order_status(order_id)

**Purpose:** Retrieve the current status of an existing customer order.

**When to use:**

- When the user asks about order status.
- When the user asks about shipping progress.
- When the user asks about delivery status.
- When the user asks about estimated delivery.

**Input:**

```python
get_order_status("ORD001")
```

**Example Output:**

```json
{
    "order_id": "ORD001",
    "status": "Shipped",
    "estimated_delivery": "30 December 2026"
}
```

### 2. get_customer(customer_id)

**Purpose:** Retrieve customer account information.

**When to use:**

- When the user asks for customer details.
- When the user asks for customer name or email.
- When the user asks about membership level.

**Input:**

```python
get_customer("CUST002")
```

**Example Output:**

```json
{
    "customer_id": "CUST002",
    "name": "Priya Sharma",
    "email": "priya@example.com",
    "membership": "Silver"
}
```

### 3. calculate_discount(amount, percent)

**Purpose:** Calculate the discount amount and final payable price.

**When to use:**

- When the user asks for a percentage-based discount.
- When the user wants to calculate savings.
- When the user wants to know the final price after a discount.

**Input:**

```python
calculate_discount(5000, 20)
```

**Example Output:**

```json
{
    "original_amount": 5000,
    "discount_percent": 20,
    "discount_amount": 1000.0,
    "final_amount": 4000.0
}
```

## Input Validation

The tool functions include input validation to prevent invalid data from being processed.

### Order and Customer Validation

- Empty order IDs are rejected.
- Empty customer IDs are rejected.
- Non-string order IDs are rejected.
- Non-string customer IDs are rejected.
- IDs are stripped of surrounding whitespace.
- IDs are converted to uppercase before lookup.
- Unknown IDs return appropriate not-found responses.

### Discount Validation

- Negative purchase amounts are rejected.
- Discount percentages below 0 are rejected.
- Discount percentages above 100 are rejected.
- String values are rejected for numeric inputs.
- Boolean values are rejected as numeric inputs.
- NaN values are rejected.
- Positive and negative infinity values are rejected.

## Tool Loop Implementation

The reusable tool loop is implemented in `tool_loop.py`.

### Execution Process

1. Receive a user question.
2. Validate the user question.
3. Add the user question to the conversation message list.
4. Send the messages and available tool schemas to the LLM.
5. Check whether the assistant requested any tool calls.
6. Identify the requested tool and its arguments.
7. Execute the corresponding Python function.
8. Append the tool execution result to the message list.
9. Call the LLM again with the updated conversation.
10. Continue until the LLM returns normal text.
11. Stop further tool execution after a maximum of 5 rounds.
12. If the maximum rounds are reached, make one final LLM call with `tool_choice="none"`.
13. Validate the final assistant response.
14. Append the final LLM response to the conversation history.

### Workflow Diagram

```mermaid
flowchart TD
    A[User Question] --> B[Validate Question]
    B --> C[Call LLM]
    C --> D{Tool Calls?}
    D -->|No| E[Validate Final Text]
    E --> F[Return Final Answer]
    D -->|Yes| G[Execute Tool Functions]
    G --> H[Append Tool Results]
    H --> I{Maximum 5 Rounds?}
    I -->|No| C
    I -->|Yes| J[Final LLM Call]
    J --> K[Disable Tool Calling]
    K --> L[Validate Final Response]
    L --> M[Return Conversation]
```

### Important Implementation Details

- Uses OpenAI-compatible function calling.
- Uses `tool_choice="auto"` to allow the LLM to decide when tools are required.
- Supports multiple tool calls in a single round.
- Uses `tool_call_id` to associate tool results with corresponding requests.
- Handles invalid JSON tool arguments.
- Handles unexpected tool execution errors.
- Validates tool names and argument types.
- Validates order IDs and customer IDs.
- Validates discount calculation inputs.
- Handles invalid numeric values, NaN, and infinity.
- Checks for empty LLM responses.
- Checks whether the API response contains usable choices.
- Validates empty user questions.
- Returns the complete conversation message list.
- Prevents a sixth tool execution round.
- Makes one final LLM call after reaching the maximum tool execution rounds.
- Uses `tool_choice="none"` for the final call to prevent additional tool execution.
- Appends the final assistant response to the conversation history.

## Configuration

The project uses environment variables stored in `.env`.

Example configuration:

```env
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1
MODEL_NAME=qwen2.5:3b
MAX_TOOL_ROUNDS=5
```

### Local Model

The project uses the following Ollama model for the current configuration and bonus experiment:

```text
qwen2.5:3b
```

Check installed models:

```powershell
ollama list
```

Pull the model if it is not installed:

```powershell
ollama pull qwen2.5:3b
```

Check whether Ollama is running:

```powershell
ollama ps
```

Ollama normally runs as a background service on port `11434`. If it is already running, there is no need to start another `ollama serve` process.

## Installation

### Step 1: Create Virtual Environment

```powershell
python -m venv .venv
```

### Step 2: Activate Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a local `.env` file and add your Ollama configuration using `.env.example` as a reference.

### Step 5: Verify Ollama

```powershell
ollama list
```

Make sure `qwen2.5:3b` is available.

## Running the Application

Execute:

```powershell
python main.py
```

The application runs five questions and displays:

- User question.
- LLM call rounds.
- Selected tool.
- Tool arguments.
- Tool execution results.
- Final assistant response.
- Complete conversation message list.

All five conversations are saved to:

```text
outputs/conversations.json
```

## Test Questions and Results

The main application was tested with five questions.

| Test | User Question | Expected Tool | Result |
|---|---|---|---|
| 1 | What is the current status of order ORD001? | get_order_status | PASS |
| 2 | Find customer details for CUST002. | get_customer | PASS |
| 3 | Calculate a 20% discount on 5000. | calculate_discount | PASS |
| 4 | Find order ORD003 status and customer CUST003 membership. | Two tools | PASS |
| 5 | Explain what a percentage discount means. | No tool | PASS |

### Test 1: Order Status

**Input:**

```text
What is the current status of order ORD001?
```

**Result:**

```text
Order ID: ORD001
Status: Shipped
Estimated Delivery: 30 December 2026
```

**Tool Used:** `get_order_status`

### Test 2: Customer Details

**Input:**

```text
Find customer details for CUST002,
including name, email and membership.
```

**Result:**

```text
Customer ID: CUST002
Name: Priya Sharma
Email: priya@example.com
Membership: Silver
```

**Tool Used:** `get_customer`

### Test 3: Discount Calculation

**Input:**

```text
Calculate a 20% discount on an amount of 5000.
```

**Result:**

```text
Original Amount: 5000
Discount Percentage: 20%
Discount Amount: 1000
Final Payable Amount: 4000
```

**Tool Used:** `calculate_discount`

### Test 4: Multiple Tool Calls

**Input:**

```text
What is the status of order ORD003 and
what is the membership level of customer CUST003?
```

**Results:**

```text
Order ID: ORD003
Status: Delivered

Customer ID: CUST003
Name: Rahul Kumar
Membership: Platinum
```

**Tools Used:**

- `get_order_status`
- `get_customer`

Both tools were successfully executed within the same LLM tool-calling round.

### Test 5: No Tool Required

**Input:**

```text
Explain what a percentage discount means with a simple example.
```

**Result:**

The LLM explained percentage discounts using a $100 item and a 20% discount.

```text
Original Price: $100
Discount: 20%
Discount Amount: $20
Final Price: $80
```

**Tool Used:** None.

The model returned a normal text response without requesting any tool.

## Main Application Results

**Actual execution result:**

```text
Total Questions: 5
Successful Questions: 5
Failed Questions: 0

Overall Result: ALL FIVE QUESTIONS PASSED

Conversation saved to outputs/conversations.json
```

## Unit Testing

Unit tests were implemented using Pytest.

Run the tests:

```powershell
python -m pytest -v
```

### Recorded Execution Result

**Environment:** Windows, Python 3.14.10, Pytest 9.2.0

```text
27 passed
```

### Unit Test Summary

| Test Case | Result |
|---|---|
| Order status retrieval | PASS |
| Customer information retrieval | PASS |
| Discount calculation | PASS |
| Invalid discount handling | PASS |
| Unknown order handling | PASS |
| Tool execution | PASS |
| Unknown tool handling | PASS |
| Maximum tool rounds final response | PASS |
| Invalid JSON tool arguments | PASS |
| Unexpected tool execution error | PASS |
| Maximum five-round enforcement | PASS |
| Empty order ID validation | PASS |
| Empty customer ID validation | PASS |
| Invalid order ID type | PASS |
| Invalid customer ID type | PASS |
| Invalid amount type | PASS |
| Invalid percentage type | PASS |
| Boolean amount rejection | PASS |
| NaN amount rejection | PASS |
| Infinite amount rejection | PASS |
| NaN percentage rejection | PASS |
| Infinite percentage rejection | PASS |
| Non-dictionary tool arguments | PASS |
| Empty LLM response validation | PASS |
| Empty assistant content validation | PASS |
| Whitespace assistant content validation | PASS |
| Empty user question validation | PASS |

**Recorded Result: 27/27 tests passed.**

## Maximum Tool Rounds Test

An automated test verifies that the application does not exceed the configured maximum of five tool execution rounds.

The test verifies:

1. Five consecutive tool-call rounds are simulated.
2. The tool executes exactly five times.
3. No sixth tool execution occurs.
4. One additional LLM call generates the final response.
5. The final LLM call uses `tool_choice="none"`.
6. The final assistant response is appended to the conversation.

The test uses mocked LLM responses and does not require repeated real API calls.

**Test Name:**

```python
test_tool_loop_stops_after_five_tool_rounds
```

**Result: PASS**

## Error Handling Tests

### 1. Invalid JSON Tool Arguments

Test name:

```python
test_invalid_json_tool_arguments
```

Verifies that malformed JSON tool arguments are caught and an error result is appended to the conversation.

**Result: PASS**

### 2. Unexpected Tool Execution Error

Test name:

```python
test_unexpected_tool_execution_error
```

Verifies that an unexpected tool execution exception is caught and converted into an error result without immediately terminating the tool loop.

**Result: PASS**

## Input Validation Tests

Additional tests verify that invalid inputs are rejected safely.

### Order and Customer IDs

- Empty order ID.
- Empty customer ID.
- Invalid order ID type.
- Invalid customer ID type.

### Discount Calculation

- Invalid amount type.
- Invalid percentage type.
- Boolean amount.
- NaN amount.
- Infinite amount.
- NaN percentage.
- Infinite percentage.

### Tool Executor

- Non-dictionary tool arguments.

### LLM Response Validation

- Empty LLM response.
- Empty assistant content.
- Whitespace-only assistant content.
- Empty user question.

All these validation tests passed in the recorded test run.

## Bonus Challenge: Vague vs Clear Tool Descriptions

### Objective

Compare how vague and clear tool descriptions influence LLM tool selection and argument selection.

The experiment uses two different tool-description configurations:

1. Vague descriptions.
2. Clear descriptions.

The comparison uses the same model, questions, neutral tool names, argument names, and shared system prompt for both configurations. The tool descriptions are the variable being compared.

### Experimental Setup

| Configuration | Details |
|---|---|
| Model | Qwen2.5:3b |
| Runtime | Ollama |
| Vague descriptions | Generic descriptions that do not explain the tool's purpose |
| Clear descriptions | Specific purpose, required inputs, returned information, and usage restrictions |
| Test questions | 20 |
| Trials per question | 5 |
| Total attempts per configuration | 100 |
| Tool selection mode | `tool_choice="required"` |

Each configuration uses 20 questions and repeats each question five times.

This produces 100 tool-selection attempts for vague descriptions and 100 for clear descriptions.

### Experiment 1: Vague Tool Descriptions

The vague configuration uses generic tool descriptions that provide little information about the purpose of each tool.

Examples:

```python
"description": "Gets information."
```

For the discount tool:

```python
"description": "Calculates something."
```

These descriptions do not clearly explain:

- When the tool should be used.
- What input it requires.
- What information it returns.
- When it should not be used.

### Experiment 2: Clear Tool Descriptions

The clear descriptions provide specific information about each tool.

**get_order_status**

Explains that the tool should be used for order shipping, processing, delivery status, and estimated delivery date.

**get_customer**

Explains that the tool should be used for customer name, email address, and membership information.

**calculate_discount**

Explains that the tool should be used for percentage discounts, savings, and final payable price.

The descriptions also specify required inputs, expected outputs, and situations where each tool should not be used.

### Experimental Results

The following table reports the observed results from the different runs.

| Experiment | Temperature | Vague Accuracy | Clear Accuracy |
|---|---:|---:|---:|
| Initial 20-question run | 0.2 | 20% | 100% |
| Revised shared system prompt | 0.2 | 22% | 100% |
| Latest run | 0.5 | 20% | 100% |

**Latest execution:**

```text
Model: qwen2.5:3b
Temperature: 0.5

Total Questions: 20
Trials per Question: 5
Total Attempts per Configuration: 100

Vague Description Accuracy: 20%
Clear Description Accuracy: 100%
```

### Latest Category-wise Results

The latest temperature 0.5 experiment produced the following vague-description results:

| Category | Attempts | Correct | Accuracy |
|---|---:|---:|---:|
| Order status | 35 | 15 | 42.86% |
| Customer details | 35 | 5 | 14.29% |
| Discount calculation | 30 | 0 | 0% |
| **Total** | **100** | **20** | **20%** |

The clear-description configuration achieved 100% accuracy across the 100 attempts in this experiment.

### Best Observed Vague-Description Result

In the revised shared-system-prompt run at temperature 0.2, vague descriptions achieved 22% accuracy.

| Metric | Vague Descriptions | Clear Descriptions |
|---|---:|---:|
| Total attempts | 100 | 100 |
| Correct selections | 22 | 100 |
| Incorrect selections | 78 | 0 |
| Accuracy | 22% | 100% |

This was the best observed vague-description result among the recorded experiments.

### Observation

The experiments show that specific tool descriptions substantially improved tool selection and argument selection in this benchmark.

The latest run achieved:

- 20% accuracy with vague descriptions.
- 100% accuracy with clear descriptions.

The revised system-prompt run at temperature 0.2 achieved 22% accuracy with vague descriptions and 100% with clear descriptions.

Clear descriptions help the model understand each tool's intended purpose, required parameters, expected results, and usage restrictions.

**Experimental limitations:**

- The benchmark contains 20 questions, each repeated five times. It represents 100 attempts per configuration, not 100 unique questions.
- The results apply to the tested model, prompts, schemas, and questions. They do not guarantee the same accuracy with other models or datasets.
- `tool_choice="required"` forces a tool call. Therefore, this experiment evaluates tool selection and argument correctness rather than whether a tool is necessary for a user question.
- The vague-description results are actual observed results and should not be artificially changed to produce a desired accuracy.

### Bonus Experiment Conclusion

The experiment demonstrates that clear tool descriptions can improve LLM tool selection and argument accuracy.

In the latest run, clear descriptions achieved 100% accuracy compared with 20% for vague descriptions.

The best observed vague-description result was 22% in the revised system-prompt run.

The comparison supports the importance of writing specific and informative tool descriptions when building reliable LLM tool-calling applications.

### Running the Bonus Experiment

```powershell
python bonus.py
```

The 20-question comparison results are saved in:

```text
outputs/bonus_comparison_20q.json
```

The earlier bonus comparison output is stored separately in:

```text
outputs/bonus_comparison.json
```

## Conversation Output

The complete message history for all five main questions is stored in:

```text
outputs/conversations.json
```

Each conversation includes:

- System message.
- User message.
- Assistant tool-call message, when applicable.
- Tool execution result.
- Final assistant response.
- Execution status.

## Bonus Output

The detailed 20-question bonus experiment results are stored in:

```text
outputs/bonus_comparison_20q.json
```

This file records the latest 20-question experiment, including:

- Model name.
- Experiment configuration.
- Total number of questions.
- Number of trials.
- Vague-description accuracy.
- Clear-description accuracy.
- Expected tools.
- Selected tools.
- Expected arguments.
- Selected arguments.
- Correctness of each selection.

The earlier comparison output is stored in:

```text
outputs/bonus_comparison.json
```

Use the 20-question output when reviewing the latest larger experiment.

## Key Concepts Learned

1. LLM function calling.
2. Tool schemas and JSON parameters.
3. Writing specific tool descriptions.
4. Tool selection based on user intent.
5. Executing Python functions from LLM tool calls.
6. Reusable tool-calling loops.
7. Multiple tool calls in one round.
8. Appending tool results to conversation history.
9. Maximum tool execution rounds.
10. Handling tool execution errors.
11. Invalid JSON argument handling.
12. Testing LLM tool integrations.
13. Importance of clear tool descriptions.
14. Disabling additional tool calls after reaching the maximum execution limit.
15. Generating a final LLM response using existing tool results.
16. Mocking LLM responses to test tool-loop behavior.
17. Input validation and error handling.
18. Handling empty LLM responses.
19. Testing non-dictionary tool arguments.
20. Verifying execution limits with automated tests.
21. Comparing vague and clear tool descriptions.
22. Evaluating tool-selection accuracy over repeated trials.

## Conclusion

Successfully implemented a reusable LLM Tool Loop using Python, the OpenAI-compatible API, and Ollama.

Three tools were created for order tracking, customer information retrieval, and discount calculations.

The application successfully completed all five demonstration questions, including multiple tool calls in one round and a question that required no tool execution.

The maximum tool execution round handling was implemented to allow one final LLM call after reaching the configured limit. Tool calling is disabled during this final call, allowing the model to generate a response from the available tool results.

Additional validation and automated tests were implemented for invalid inputs, malformed JSON arguments, unexpected tool execution errors, empty LLM responses, and maximum tool-round enforcement.

The bonus experiment compared vague and clear tool descriptions across 20 questions and five trials per question.

In the latest experiment, vague descriptions achieved 20% accuracy, while clear descriptions achieved 100% accuracy. The best observed vague-description result across the recorded runs was 22%.

The complete conversation histories and bonus comparison results were saved in JSON format for submission and evaluation.

### Final Project Status

- **Core Task:** Completed Successfully
- **Main Application:** 5/5 Questions Passed
- **Unit Tests:** 27/27 Passed
- **Bonus Experiment:** 20 Questions × 5 Trials
- **Latest Vague Description Accuracy:** 20%
- **Latest Clear Description Accuracy:** 100%
- **Best Observed Vague Description Accuracy:** 22%
- **Conversation Output:** Saved
- **Bonus Comparison Output:** Saved

**Project Status: COMPLETED SUCCESSFULLY.**