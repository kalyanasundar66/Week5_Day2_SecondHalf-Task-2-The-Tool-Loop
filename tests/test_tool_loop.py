import json

import pytest

from tools.tool_functions import (
    get_order_status,
    get_customer,
    calculate_discount
)

from services.tool_executor import execute_tool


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