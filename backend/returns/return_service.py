
# -----------------------------------------
# RETURN ELIGIBILITY CHECKER
# Checks whether an order can be returned
# using policies stored in MySQL
# -----------------------------------------

from database import get_db_connection
from datetime import date


def check_return_eligibility(order_id):

    connection = None
    cursor = None
    order = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                o.order_id,
                o.order_status,
                o.delivery_date,
                p.product_name,
                p.category,
                p.returnable,
                rp.return_window_days,
                rp.conditions,
                rp.refund_available,
                EXISTS (
                    SELECT 1
                    FROM return_requests rr
                    WHERE rr.order_id = o.order_id
                      AND rr.request_status NOT IN ('Rejected', 'Cancelled')
                ) AS has_return_request
            FROM orders o
            JOIN products p
                ON o.product_id = p.product_id
            LEFT JOIN return_policies rp
                ON p.category = rp.product_category
            WHERE o.order_id = %s
        """

        cursor.execute(query, (order_id,))
        order = cursor.fetchone()

    except Exception as e:

        print("Return eligibility error:", e)

        return {
            "eligible": False,
            "reason": "Unable to check return eligibility. Please try again."
        }

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()

    # -----------------------------------------
    # 1. CHECK WHETHER ORDER EXISTS
    # -----------------------------------------

    if not order:

        return {
            "eligible": False,
            "reason": "Order not found."
        }

    # Tell the customer before asking for a return reason.
    if order["has_return_request"]:

        return {
            "eligible": False,
            "reason": "A return request already exists for this order."
        }

    # -----------------------------------------
    # 2. CHECK WHETHER PRODUCT IS RETURNABLE
    # -----------------------------------------

    if not order["returnable"]:

        return {
            "eligible": False,
            "reason": "This product cannot be returned."
        }

    # -----------------------------------------
    # 3. CHECK WHETHER RETURN POLICY EXISTS
    # -----------------------------------------

    if order["return_window_days"] is None:

        return {
            "eligible": False,
            "reason": "Return policy is not available for this product."
        }

    return_window_days = order["return_window_days"]

    if return_window_days <= 0:

        return {
            "eligible": False,
            "reason": "This product category is non-returnable."
        }

    # -----------------------------------------
    # 4. CHECK DELIVERY STATUS
    # -----------------------------------------

    if order["order_status"] != "Delivered":

        return {
            "eligible": False,
            "reason": "Only delivered orders can be returned."
        }

    # -----------------------------------------
    # 5. CHECK DELIVERY DATE
    # -----------------------------------------

    if order["delivery_date"] is None:

        return {
            "eligible": False,
            "reason": "Delivery date is not available."
        }

    # -----------------------------------------
    # 6. CALCULATE DAYS SINCE DELIVERY
    # -----------------------------------------

    days_since_delivery = (
        date.today() - order["delivery_date"]
    ).days

    if days_since_delivery < 0:

        return {
            "eligible": False,
            "reason": "Invalid delivery date."
        }

    # -----------------------------------------
    # 7. CHECK CATEGORY RETURN WINDOW
    # -----------------------------------------

    if days_since_delivery > return_window_days:

        return {
            "eligible": False,
            "reason": (
                f"The {return_window_days}-day return window has expired."
            ),
            "days_since_delivery": days_since_delivery,
            "return_window_days": return_window_days
        }

    # -----------------------------------------
    # 8. RETURN ELIGIBLE RESULT
    # -----------------------------------------

    return {
        "eligible": True,
        "reason": "The order is eligible for return.",
        "order_id": order["order_id"],
        "product": order["product_name"],
        "category": order["category"],
        "days_since_delivery": days_since_delivery,
        "return_window_days": return_window_days,
        "conditions": order["conditions"],
        "refund_available": order["refund_available"]
    }


# -----------------------------------------
# TEST RETURN ELIGIBILITY
# -----------------------------------------

if __name__ == "__main__":

    test_order_id = 25

    result = check_return_eligibility(test_order_id)

    print("\nReturn Eligibility Result")
    print("-------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
