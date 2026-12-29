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
- Qwen2.5:1.5b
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
│   └── bonus_comparison.json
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
MODEL_NAME=qwen2.5:1.5b
MAX_TOOL_ROUNDS=5
```

### Local Model

The project uses the following Ollama model:

```text
qwen2.5:1.5b
```

Check installed models:

```powershell
ollama list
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

Create a local `.env` file and add your Ollama configuration.

### Step 5: Verify Ollama

```powershell
ollama list
```

Make sure `qwen2.5:1.5b` is available.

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

The application was tested with five questions.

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

### Latest Actual Execution Result

**Environment:** Windows, Python 3.14.10, Pytest 9.2.0

```text
================================================== test session starts ==================================================
platform win32 -- Python 3.14.10
pytest-9.2.0

collected 27 items

tests/test_tool_loop.py::test_get_order_status PASSED
tests/test_tool_loop.py::test_get_customer PASSED
tests/test_tool_loop.py::test_calculate_discount PASSED
tests/test_tool_loop.py::test_invalid_discount PASSED
tests/test_tool_loop.py::test_unknown_order PASSED
tests/test_tool_loop.py::test_execute_tool PASSED
tests/test_tool_loop.py::test_unknown_tool PASSED
tests/test_tool_loop.py::test_max_tool_rounds_generates_final_response PASSED
tests/test_tool_loop.py::test_invalid_json_tool_arguments PASSED
tests/test_tool_loop.py::test_unexpected_tool_execution_error PASSED
tests/test_tool_loop.py::test_tool_loop_stops_after_five_tool_rounds PASSED
tests/test_tool_loop.py::test_empty_order_id PASSED
tests/test_tool_loop.py::test_empty_customer_id PASSED
tests/test_tool_loop.py::test_invalid_order_id_type PASSED
tests/test_tool_loop.py::test_invalid_customer_id_type PASSED
tests/test_tool_loop.py::test_invalid_amount_type PASSED
tests/test_tool_loop.py::test_invalid_percent_type PASSED
tests/test_tool_loop.py::test_boolean_amount_rejected PASSED
tests/test_tool_loop.py::test_nan_amount_rejected PASSED
tests/test_tool_loop.py::test_infinite_amount_rejected PASSED
tests/test_tool_loop.py::test_nan_percent_rejected PASSED
tests/test_tool_loop.py::test_infinite_percent_rejected PASSED
tests/test_tool_loop.py::test_non_dictionary_tool_arguments PASSED
tests/test_tool_loop.py::test_empty_llm_response PASSED
tests/test_tool_loop.py::test_empty_assistant_content PASSED
tests/test_tool_loop.py::test_whitespace_assistant_content PASSED
tests/test_tool_loop.py::test_empty_user_question PASSED

================================================== 27 passed in 2.51s ==================================================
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

**Final Result: 27/27 tests passed in 2.51 seconds.**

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

All these validation tests passed successfully.

## Bonus Challenge: Vague vs Clear Tool Descriptions

### Objective

Compare how vague and clear tool descriptions influence LLM tool selection.

The experiment uses two different tool-description configurations and evaluates five questions using each configuration.

### Experimental Setup

| Configuration | Details |
|---|---|
| Model | Qwen2.5:1.5b |
| Runtime | Ollama |
| Vague descriptions | "Gets information." |
| Clear descriptions | Specific purpose, required inputs, returned information, and usage restrictions |
| Test questions | 5 |
| Total tool-selection attempts | 10 |

### Experiment 1: Vague Tool Descriptions

Both tools use the following description:

```python
"description": "Gets information."
```

This description does not explain:

- When the tool should be used.
- What input it requires.
- What information it returns.
- When the tool should not be used.

### Experiment 2: Clear Tool Descriptions

The `get_order_status` tool explains that it should be used for order shipping, processing, delivery status, and estimated delivery date.

The `get_customer` tool explains that it should be used for customer name, email address, and membership information.

The descriptions also specify required inputs, expected outputs, and situations where each tool should not be used.

### Five Test Questions

| Test | Question | Expected Tool |
|---|---|---|
| 1 | Check ORD001 shipping status and delivery date. | get_order_status |
| 2 | Retrieve name, email, and membership for CUST001. | get_customer |
| 3 | Check whether ORD002 is processing or shipped. | get_order_status |
| 4 | Retrieve the account profile for CUST003. | get_customer |
| 5 | Find the delivery status of ORD003. | get_order_status |

### Actual Latest Execution Results

**Experiment 1: Vague Descriptions**

```text
Total Questions: 5
Correct Selections: 5
Incorrect Selections: 0
Accuracy: 100.00%
```

**Experiment 2: Clear Descriptions**

```text
Total Questions: 5
Correct Selections: 5
Incorrect Selections: 0
Accuracy: 100.00%
```

### Final Comparison

| Metric | Vague Descriptions | Clear Descriptions |
|---|---:|---:|
| Total questions | 5 | 5 |
| Correct selections | 5 | 5 |
| Incorrect selections | 0 | 0 |
| Accuracy | 100% | 100% |

### Question-wise Comparison

| Question | Vague | Clear |
|---|---|---|
| 1 | CORRECT | CORRECT |
| 2 | CORRECT | CORRECT |
| 3 | CORRECT | CORRECT |
| 4 | CORRECT | CORRECT |
| 5 | CORRECT | CORRECT |

### Observation

Qwen2.5:1.5b selected the correct tool in all five test cases with both vague and clear descriptions.

The vague descriptions did not cause incorrect tool selection in this experiment.

The model was able to identify the appropriate tools using the function names, parameter names, and user requests.

Although clear descriptions did not improve measured accuracy in this particular experiment, they provide better documentation and explain the purpose, required inputs, expected outputs, and usage restrictions of each tool.

**Important:** An incorrect selection is not guaranteed when using vague descriptions. Actual tool selection depends on the LLM model and its interpretation of the available tool definitions. The experiment reports the actual results rather than assuming a failure.

### Bonus Experiment Conclusion

Both configurations achieved 100% accuracy in this experiment.

The experiment successfully compares vague and clear tool descriptions, but does not demonstrate an accuracy improvement because both configurations achieved the same result.

### Running the Bonus Experiment

```powershell
python bonus.py
```

The comparison results are saved in:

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

The bonus experiment results are stored separately in:

```text
outputs/bonus_comparison.json
```

This file contains:

- Model name.
- Total number of questions.
- Vague-description accuracy.
- Clear-description accuracy.
- Selected tools.
- Selected arguments.
- Correctness of each selection.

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

## Conclusion

Successfully implemented a reusable LLM Tool Loop using Python, the OpenAI-compatible API, and Ollama.

Three tools were created for order tracking, customer information retrieval, and discount calculations.

The application successfully completed all five demonstration questions, including multiple tool calls in one round and a question that required no tool execution.

The maximum tool execution round handling was implemented to allow one final LLM call after reaching the configured limit. Tool calling is disabled during this final call, allowing the model to generate a response from the available tool results.

Additional validation and automated tests were implemented for invalid inputs, malformed JSON arguments, unexpected tool execution errors, empty LLM responses, and maximum tool-round enforcement.

The bonus experiment compared vague and clear tool descriptions across five questions. Both configurations achieved 100% accuracy with the selected model. The results were recorded without claiming an improvement that the experiment did not demonstrate.

The complete conversation histories and bonus comparison results were saved in JSON format for submission and evaluation.

### Final Project Status

- **Core Task:** Completed Successfully
- **Main Application:** 5/5 Questions Passed
- **Unit Tests:** 27/27 Passed
- **Test Execution Time:** 2.51 seconds
- **Bonus Experiment:** 10 Tool-Selection Attempts Completed
- **Vague Description Accuracy:** 100%
- **Clear Description Accuracy:** 100%
- **Conversation Output:** Saved
- **Bonus Comparison Output:** Saved

**Project Status: COMPLETED SUCCESSFULLY.**