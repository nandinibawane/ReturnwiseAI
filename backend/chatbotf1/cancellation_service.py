
from database import get_db_connection


CANCELLABLE_STATUSES = [
    "Pending",
    "Confirmed",
    "Processing"
]


def check_cancellation_eligibility(order_id: int):

    connection = get_db_connection()

    if not connection:
        return {
            "success": False,
            "message": "Database connection failed."
        }

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT order_id, cust_id, product_id,
                   quantity, order_status, payment_status
            FROM orders
            WHERE order_id = %s
        """

        cursor.execute(query, (order_id,))
        order = cursor.fetchone()

        if not order:
            return {
                "success": False,
                "message": "Order not found."
            }

        status = order["order_status"]

        if status == "Cancelled":
            return {
                "success": False,
                "message": "This order has already been cancelled."
            }

        if status not in CANCELLABLE_STATUSES:
            return {
                "success": False,
                "message": (
                    f"This order cannot be cancelled because "
                    f"its current status is {status}."
                )
            }

        return {
            "success": True,
            "message": "Order is eligible for cancellation.",
            "order": order
        }

    except Exception as e:
        print("Cancellation eligibility error:", e)

        return {
            "success": False,
            "message": "Unable to check cancellation eligibility."
        }

    finally:
        cursor.close()
        connection.close()

def cancel_order(order_id: int):

    connection = get_db_connection()

    if not connection:
        return {
            "success": False,
            "message": "Database connection failed."
        }

    cursor = connection.cursor(dictionary=True)

    try:
        # Check the order again before updating
        cursor.execute(
            """
            SELECT order_status
            FROM orders
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,)
        )

        order = cursor.fetchone()

        if not order:
            connection.rollback()
            return {
                "success": False,
                "message": "Order not found."
            }

        if order["order_status"] not in CANCELLABLE_STATUSES:
            connection.rollback()
            return {
                "success": False,
                "message": "This order can no longer be cancelled."
            }

        # Update order status
        cursor.execute(
            """
            UPDATE orders
            SET order_status = 'Cancelled'
            WHERE order_id = %s
            """,
            (order_id,)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Your order has been cancelled successfully."
        }

    except Exception as e:
        connection.rollback()
        print("Order cancellation error:", e)

        return {
            "success": False,
            "message": "Unable to cancel the order."
        }

    finally:
        cursor.close()
        connection.close()