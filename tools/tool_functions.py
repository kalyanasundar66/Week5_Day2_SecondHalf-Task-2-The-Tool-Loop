def get_order_status(order_id: str) -> dict:
    """
    Retrieve order status using an order ID.
    """

    orders = {
        "ORD001": {
            "order_id": "ORD001",
            "status": "Shipped",
            "estimated_delivery": "30 December 2026"
        },
        "ORD002": {
            "order_id": "ORD002",
            "status": "Processing",
            "estimated_delivery": "2 January 2027"
        },
        "ORD003": {
            "order_id": "ORD003",
            "status": "Delivered",
            "estimated_delivery": "25 December 2026"
        }
    }

    return orders.get(
        order_id.upper(),
        {
            "order_id": order_id,
            "status": "Not Found",
            "message": "Order ID does not exist."
        }
    )


def get_customer(customer_id: str) -> dict:
    """
    Retrieve customer information using a customer ID.
    """

    customers = {
        "CUST001": {
            "customer_id": "CUST001",
            "name": "Arun Kumar",
            "email": "arun@example.com",
            "membership": "Gold"
        },
        "CUST002": {
            "customer_id": "CUST002",
            "name": "Priya Sharma",
            "email": "priya@example.com",
            "membership": "Silver"
        },
        "CUST003": {
            "customer_id": "CUST003",
            "name": "Rahul Kumar",
            "email": "rahul@example.com",
            "membership": "Platinum"
        }
    }

    return customers.get(
        customer_id.upper(),
        {
            "customer_id": customer_id,
            "message": "Customer not found."
        }
    )


def calculate_discount(amount: float, percent: float) -> dict:
    """
    Calculate discount and final payable amount.
    """

    if amount < 0:
        raise ValueError("Amount cannot be negative.")

    if not 0 <= percent <= 100:
        raise ValueError("Discount percent must be between 0 and 100.")

    discount = amount * (percent / 100)
    final_amount = amount - discount

    return {
        "original_amount": round(amount, 2),
        "discount_percent": percent,
        "discount_amount": round(discount, 2),
        "final_amount": round(final_amount, 2)
    }