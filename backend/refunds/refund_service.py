
from database import get_db_connection


def get_refund_details(order_id: int):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
            
                r.refund_id,
                rr.request_id,
                rr.order_id,
                r.refund_amount,
                r.refund_status,
                r.refund_date
            FROM refunds r
            JOIN return_requests rr
                ON r.request_id = rr.request_id
            WHERE rr.order_id = %s
            ORDER BY rr.request_id DESC
            LIMIT 1
        """

        cursor.execute(query, (order_id,))
        refund = cursor.fetchone()

        return refund

    finally:
        cursor.close()
        connection.close()
