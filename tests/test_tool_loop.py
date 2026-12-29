import json

import pytest

from tools.tool_functions import (
    get_order_status,
    get_customer,
    calculate_discount
)

from services.tool_executor import execute_tool
from unittest.mock import MagicMock, patch

import tool_loop

def test_get_order_status():

    result = get_order_status("ORD001")

    assert result["status"] == "Shipped"
    assert result["order_id"] == "ORD001"


def test_get_customer():

    result = get_customer("CUST001")

    assert result["name"] == "Arun Kumar"
    assert result["membership"] == "Gold"


def test_calculate_discount():

    result = calculate_discount(5000, 20)

    assert result["discount_amount"] == 1000
    assert result["final_amount"] == 4000


def test_invalid_discount():

    with pytest.raises(ValueError):
        calculate_discount(5000, 120)


def test_unknown_order():

    result = get_order_status("ORD999")

    assert result["status"] == "Not Found"


def test_execute_tool():

    result = execute_tool(
        "calculate_discount",
        {
            "amount": 1000,
            "percent": 10
        }
    )

    data = json.loads(result)

    assert data["final_amount"] == 900


def test_unknown_tool():

    result = execute_tool(
        "unknown_tool",
        {}
    )

    assert "error" in json.loads(result)

def test_max_tool_rounds_generates_final_response():

    tool_call = MagicMock()
    tool_call.id = "call_test123"
    tool_call.function.name = "get_order_status"
    tool_call.function.arguments = '{"order_id": "ORD001"}'

    assistant_message = MagicMock()
    assistant_message.content = None
    assistant_message.tool_calls = [tool_call]
    assistant_message.model_dump.return_value = {
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": "call_test123",
                "type": "function",
                "function": {
                    "name": "get_order_status",
                    "arguments": '{"order_id": "ORD001"}'
                }
            }
        ]
    }

    tool_response = MagicMock()
    tool_response.choices[0].message = assistant_message

    final_response = MagicMock()
    final_response.choices[0].message.content = (
        "Order ORD001 is shipped."
    )

    with patch.object(tool_loop, "MAX_TOOL_ROUNDS", 1), \
         patch.object(
             tool_loop.client.chat.completions,
             "create",
             side_effect=[tool_response, final_response]
         ) as mock_create, \
         patch.object(
             tool_loop,
             "execute_tool",
             return_value='{"order_id":"ORD001","status":"Shipped"}'
         ):

        messages = tool_loop.run_tool_loop(
            "What is the status of order ORD001?",
            print_messages=False
        )

    assert mock_create.call_count == 2

    # The final LLM call must disable further tool calls.
    assert mock_create.call_args_list[1].kwargs["tool_choice"] == "none"

    # Verify that the final answer was added to the conversation.
    assert messages[-1]["content"] == "Order ORD001 is shipped."



def test_invalid_json_tool_arguments():

    tool_call = MagicMock()
    tool_call.id = "call_invalid123"
    tool_call.function.name = "get_order_status"
    tool_call.function.arguments = '{"order_id":'

    assistant_message = MagicMock()
    assistant_message.content = None
    assistant_message.tool_calls = [tool_call]
    assistant_message.model_dump.return_value = {
        "role": "assistant",
        "content": None,
        "tool_calls": []
    }

    tool_response = MagicMock()
    tool_response.choices[0].message = assistant_message

    final_message = MagicMock()
    final_message.content = (
        "I could not process the invalid tool arguments."
    )
    final_message.tool_calls = None

    final_response = MagicMock()
    final_response.choices[0].message = final_message

    with patch.object(
        tool_loop.client.chat.completions,
        "create",
        side_effect=[tool_response, final_response]
    ):

        messages = tool_loop.run_tool_loop(
            "Check order ORD001.",
            print_messages=False
        )

    tool_messages = [
        message for message in messages
        if message["role"] == "tool"
    ]

    assert len(tool_messages) == 1
    assert "Invalid JSON" in tool_messages[0]["content"]


def test_unexpected_tool_execution_error():

    tool_call = MagicMock()
    tool_call.id = "call_error123"
    tool_call.function.name = "get_order_status"
    tool_call.function.arguments = '{"order_id": "ORD001"}'

    assistant_message = MagicMock()
    assistant_message.content = None
    assistant_message.tool_calls = [tool_call]
    assistant_message.model_dump.return_value = {
        "role": "assistant",
        "content": None,
        "tool_calls": []
    }

    tool_response = MagicMock()
    tool_response.choices[0].message = assistant_message

    final_message = MagicMock()
    final_message.content = (
        "The tool execution encountered an error."
    )
    final_message.tool_calls = None

    final_response = MagicMock()
    final_response.choices[0].message = final_message

    with patch.object(
        tool_loop.client.chat.completions,
        "create",
        side_effect=[tool_response, final_response]
    ), patch.object(
        tool_loop,
        "execute_tool",
        side_effect=RuntimeError("Unexpected test failure")
    ):

        messages = tool_loop.run_tool_loop(
            "Check order ORD001.",
            print_messages=False
        )

    tool_messages = [
        message for message in messages
        if message["role"] == "tool"
    ]

    assert len(tool_messages) == 1
    assert (
        "Unexpected tool execution error"
        in tool_messages[0]["content"]
    )


def test_tool_loop_stops_after_five_tool_rounds():

    tool_responses = []

    # Simulate five consecutive assistant tool-call responses.
    for round_number in range(1, 6):

        tool_call = MagicMock()
        tool_call.id = f"call_test_{round_number}"
        tool_call.function.name = "get_order_status"
        tool_call.function.arguments = '{"order_id": "ORD001"}'

        assistant_message = MagicMock()
        assistant_message.content = None
        assistant_message.tool_calls = [tool_call]
        assistant_message.model_dump.return_value = {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": f"call_test_{round_number}",
                    "type": "function",
                    "function": {
                        "name": "get_order_status",
                        "arguments": '{"order_id": "ORD001"}'
                    }
                }
            ]
        }

        response = MagicMock()
        response.choices[0].message = assistant_message

        tool_responses.append(response)

    # Simulate the final response after five tool rounds.
    final_message = MagicMock()
    final_message.content = (
        "The order ORD001 is shipped."
    )
    final_message.tool_calls = None

    final_response = MagicMock()
    final_response.choices[0].message = final_message

    tool_responses.append(final_response)

    with patch.object(
        tool_loop,
        "MAX_TOOL_ROUNDS",
        5
    ), patch.object(
        tool_loop.client.chat.completions,
        "create",
        side_effect=tool_responses
    ) as mock_create, patch.object(
        tool_loop,
        "execute_tool",
        return_value='{"order_id":"ORD001","status":"Shipped"}'
    ) as mock_execute:

        messages = tool_loop.run_tool_loop(
            "Check order ORD001.",
            print_messages=False
        )

    # Five tool rounds plus one final LLM call.
    assert mock_create.call_count == 6

    # Exactly five tool executions.
    assert mock_execute.call_count == 5

    # Final call must disable tool calling.
    assert (
        mock_create.call_args_list[5].kwargs["tool_choice"]
        == "none"
    )

    # Final assistant answer must be available.
    assert messages[-1]["content"] == (
        "The order ORD001 is shipped."
    )
    

# Additional input validation tests

def test_empty_order_id():
    with pytest.raises(ValueError):
        get_order_status("")


def test_empty_customer_id():
    with pytest.raises(ValueError):
        get_customer("")


def test_invalid_order_id_type():
    with pytest.raises(ValueError):
        get_order_status(123)


def test_invalid_customer_id_type():
    with pytest.raises(ValueError):
        get_customer(123)


def test_invalid_amount_type():
    with pytest.raises(ValueError):
        calculate_discount("5000", 20)


def test_invalid_percent_type():
    with pytest.raises(ValueError):
        calculate_discount(5000, "20")


def test_boolean_amount_rejected():
    with pytest.raises(ValueError):
        calculate_discount(True, 20)


def test_nan_amount_rejected():
    with pytest.raises(ValueError):
        calculate_discount(float("nan"), 20)


def test_infinite_amount_rejected():
    with pytest.raises(ValueError):
        calculate_discount(float("inf"), 20)


def test_nan_percent_rejected():
    with pytest.raises(ValueError):
        calculate_discount(5000, float("nan"))


def test_infinite_percent_rejected():
    with pytest.raises(ValueError):
        calculate_discount(5000, float("inf"))


def test_non_dictionary_tool_arguments():
    result = execute_tool(
        "get_order_status",
        ["ORD001"]
    )

    data = json.loads(result)

    assert "error" in data
    assert "dictionary" in data["error"].lower()


# LLM response validation tests

def test_empty_llm_response():
    response = MagicMock()
    response.choices = []

    with pytest.raises(ValueError, match="empty response"):
        tool_loop.get_response_message(response)


def test_empty_assistant_content():
    with pytest.raises(ValueError, match="empty assistant response"):
        tool_loop.get_valid_answer(None)


def test_whitespace_assistant_content():
    with pytest.raises(ValueError, match="empty assistant response"):
        tool_loop.get_valid_answer("   ")


def test_empty_user_question():
    with pytest.raises(ValueError, match="non-empty string"):
        tool_loop.run_tool_loop(
            "",
            print_messages=False
        )
