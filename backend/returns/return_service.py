
# Return Eligibility Checker
# Checks whether an order can be returned

from backend.database import get_db_connection
from datetime import date

RETURN_WINDOW_DAYS = 7


def check_return_eligibility(order_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                o.order_id,
                o.order_status,
                o.delivery_date,
                p.product_name,
                p.category,
                p.returnable,
                rp.conditions,
                rp.refund_available
            FROM orders o
            JOIN products p
                ON o.product_id = p.product_id
            LEFT JOIN return_policies rp
                ON p.category = rp.product_category
            WHERE o.order_id = %s
        """

        cursor.execute(query, (order_id,))
        order = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    # Check whether order exists
    if not order:
        return {
            "eligible": False,
            "reason": "Order not found."
        }

    # Check whether product is returnable
    if not order["returnable"]:
        return {
            "eligible": False,
            "reason": "This product cannot be returned."
        }

    # Check delivery status
    if order["order_status"] != "Delivered":
        return {
            "eligible": False,
            "reason": "Only delivered orders can be returned."
        }

    # Check delivery date
    if order["delivery_date"] is None:
        return {
            "eligible": False,
            "reason": "Delivery date is not available."
        }

    # Calculate days since delivery
    days_since_delivery = (
        date.today() - order["delivery_date"]
    ).days

    if days_since_delivery < 0:
        return {
            "eligible": False,
            "reason": "Invalid delivery date."
        }

    # Check fixed 7-day return window
    if days_since_delivery > RETURN_WINDOW_DAYS:
        return {
            "eligible": False,
            "reason": "The 7-day return window has expired.",
            "days_since_delivery": days_since_delivery,
            "return_window_days": RETURN_WINDOW_DAYS
        }

    # Return eligible result
    return {
        "eligible": True,
        "reason": "The order is eligible for return.",
        "product": order["product_name"],
        "days_since_delivery": days_since_delivery,
        "return_window_days": RETURN_WINDOW_DAYS,
        "conditions": order["conditions"],
        "refund_available": order["refund_available"]
    }


if __name__ == "__main__":

    result = check_return_eligibility(1)

    print("\nReturn Eligibility Result")
    print("-------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
