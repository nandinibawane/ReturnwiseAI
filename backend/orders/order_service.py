
from database import get_db_connection


def get_order_details(order_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor(dictionary=True)

        query="""SELECT
                o.order_id,
                o.cust_id,
                o.product_id,
                p.product_name,
                p.category,
                p.price,
                o.quantity,
                o.order_date,
                o.delivery_date,
                o.order_status,
                o.payment_status
            FROM orders o
            JOIN products p
                ON o.product_id = p.product_id
            WHERE o.order_id = %s
        """

        cursor.execute(query, (order_id,))

        order = cursor.fetchone()

        return order

    finally:
        cursor.close()
        connection.close()
