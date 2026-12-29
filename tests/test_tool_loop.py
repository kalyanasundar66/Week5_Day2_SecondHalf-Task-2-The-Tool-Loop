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