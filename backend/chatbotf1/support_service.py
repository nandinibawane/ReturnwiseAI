from database import get_db_connection


def create_support_ticket(order_id: int, complaint: str, category: str):
    """Create a ticket for the customer who owns the order.

    Returns the new ticket ID, or None if the order does not exist.
    """

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO support_tickets (cust_id, order_id, complaint, category)
            SELECT cust_id, order_id, %s, %s
            FROM orders
            WHERE order_id = %s
            """,
            (complaint, category, order_id)
        )

        if cursor.rowcount != 1:
            connection.rollback()
            return None

        ticket_id = cursor.lastrowid
        connection.commit()

        return ticket_id

    finally:
        cursor.close()
        connection.close()
