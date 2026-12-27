from database import get_db_connection


def get_customer_bank_account(order_id: int):
    connection = get_db_connection()

    if not connection:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                c.cust_id,
                c.account_last_four,
                c.bank_account_verified
            FROM customers c
            JOIN orders o ON c.cust_id = o.cust_id
            WHERE o.order_id = %s
        """

        cursor.execute(query, (order_id,))
        account = cursor.fetchone()

        return account

    finally:
        cursor.close()
        connection.close()

def verify_customer_bank_account(customer_id: int):
    connection = get_db_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        query = """
            UPDATE customers
            SET bank_account_verified = TRUE
            WHERE cust_id = %s
        """

        cursor.execute(query, (customer_id,))
        connection.commit()

        return cursor.rowcount > 0

    finally:
        cursor.close()
        connection.close()        