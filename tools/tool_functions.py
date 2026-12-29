
def get_order_status(order_id: str) -> dict:
    """
    Retrieve the current order status using an order ID.

    Args:
        order_id: A valid order ID such as ORD001.

    Returns:
        Dictionary containing order ID, status and estimated delivery.

    Raises:
        ValueError: If the order ID is empty or is not a string.
    """

    # Validate order ID.
    if not isinstance(order_id, str) or not order_id.strip():
        raise ValueError("A valid order ID must be provided.")

    order_id = order_id.strip().upper()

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
        order_id,
        {
            "order_id": order_id,
            "status": "Not Found",
            "message": "Order ID does not exist."
        }
    )


def get_customer(customer_id: str) -> dict:
    """
    Retrieve customer information using a customer ID.

    Args:
        customer_id: A valid customer ID such as CUST001.

    Returns:
        Dictionary containing customer ID, name, email and membership.

    Raises:
        ValueError: If the customer ID is empty or is not a string.
    """

    # Validate customer ID.
    if not isinstance(customer_id, str) or not customer_id.strip():
        raise ValueError("A valid customer ID must be provided.")

    customer_id = customer_id.strip().upper()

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
        customer_id,
        {
            "customer_id": customer_id,
            "message": "Customer not found."
        }
    )


def calculate_discount(amount: float, percent: float) -> dict:
    """
    Calculate the discount amount and final payable price.

    Args:
        amount: Original purchase amount.
        percent: Discount percentage between 0 and 100.

    Returns:
        Dictionary containing original amount, discount percentage,
        discount amount and final payable amount.

    Raises:
        ValueError: If inputs are not valid finite numbers,
                    amount is negative, or percent is outside 0–100.
    """

    # Validate numeric types. Booleans are deliberately excluded.
    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
    ):
        raise ValueError("Amount must be a valid number.")

    if (
        isinstance(percent, bool)
        or not isinstance(percent, (int, float))
    ):
        raise ValueError("Discount percent must be a valid number.")

    # Reject NaN and infinity.
    import math

    if not math.isfinite(amount):
        raise ValueError("Amount must be a finite number.")

    if not math.isfinite(percent):
        raise ValueError("Discount percent must be a finite number.")

    # Validate amount.
    if amount < 0:
        raise ValueError("Amount cannot be negative.")

    # Validate percentage.
    if not 0 <= percent <= 100:
        raise ValueError(
            "Discount percent must be between 0 and 100."
        )

    # Calculate discount.
    discount = amount * (percent / 100)
    final_amount = amount - discount

    return {
        "original_amount": round(amount, 2),
        "discount_percent": percent,
        "discount_amount": round(discount, 2),
        "final_amount": round(final_amount, 2)
    }
