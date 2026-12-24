
from backend.database import get_db_connection
from backend.returns.return_service import check_return_eligibility
from datetime import date


def create_return_request(order_id: int, return_reason: str):

    # Validate return reason
    if not return_reason or not return_reason.strip():
        return {
            "success": False,
            "message": "Please provide a return reason."
        }

    # Check return eligibility first
    eligibility = check_return_eligibility(order_id)

    if not eligibility["eligible"]:
        return {
            "success": False,
            "message": eligibility["reason"]
        }

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Check whether a pending request already exists
        cursor.execute(
            """
            SELECT request_id
            FROM return_requests
            WHERE order_id = %s
              AND request_status = 'Pending'
            """,
            (order_id,)
        )

        existing_request = cursor.fetchone()

        if existing_request:
            return {
                "success": False,
                "message": "A return request is already pending for this order.",
                "request_id": existing_request["request_id"]
            }

        # Insert new return request
        query = """
            INSERT INTO return_requests
            (order_id, return_reason, request_date, request_status)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (order_id, return_reason.strip(), date.today(), "Pending")
        )

        connection.commit()

        return {
            "success": True,
            "message": "Return request submitted successfully.",
            "request_id": cursor.lastrowid,
            "order_id": order_id,
            "return_reason": return_reason.strip(),
            "request_status": "Pending"
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
