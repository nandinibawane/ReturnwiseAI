
from backend.database import get_db_connection


def get_order_details(order_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                order_id,
                cust_id,
                product_id,
                quantity,
                order_date,
                delivery_date,
                order_status,
                payment_status
            FROM orders
            WHERE order_id = %s
        """

        cursor.execute(query, (order_id,))

        order = cursor.fetchone()

        return order

    finally:
        cursor.close()
        connection.close()
