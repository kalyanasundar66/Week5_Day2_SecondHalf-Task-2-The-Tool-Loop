TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "Use this tool ONLY when the user asks about an existing "
                "order's delivery progress, shipping status, processing "
                "status, or estimated delivery date. Requires an order_id. "
                "Returns the order ID, current status, and estimated "
                "delivery date. Do not use this for customer profile "
                "questions or discount calculations."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID, such as ORD001."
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
                "Use this tool ONLY when the user asks for a customer's "
                "personal or account information, such as name, email, "
                "or membership level. Requires a customer_id. Returns "
                "the customer ID, name, email, and membership type. "
                "Do not use this for order tracking or discount calculations."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "The customer ID, such as CUST001."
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
                "Use this tool ONLY when the user asks to calculate a "
                "percentage-based discount, savings, or final payable "
                "price for a given purchase amount. Requires amount and "
                "discount percent. Returns original amount, discount "
                "percentage, discount amount, and final payable amount. "
                "Do not use for customer records or order tracking."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "Original purchase amount."
                    },
                    "percent": {
                        "type": "number",
                        "description": "Discount percentage from 0 to 100."
                    }
                },
                "required": ["amount", "percent"],
                "additionalProperties": False
            }
        }
    }
]