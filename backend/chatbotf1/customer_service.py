from database import get_db_connection


def get_customer_orders(email):

    connection = get_db_connection()

    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
        SELECT
            c.cust_id,
            c.cust_name,
            c.email,
            o.order_id,
            o.product_id,
            p.product_name,
            o.order_status
        FROM customers c
        JOIN orders o
            ON c.cust_id = o.cust_id
        JOIN products p
            ON o.product_id = p.product_id
        WHERE c.email = %s
        """

        cursor.execute(query, (email,))
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
