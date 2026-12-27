
from database import get_db_connection
from returns.return_service import check_return_eligibility
from datetime import date


# -----------------------------------------
# CREATE RETURN REQUEST
# -----------------------------------------

def create_return_request(order_id: int, return_reason: str):

    # 1. Validate order ID
    if not isinstance(order_id, int) or order_id <= 0:
        return {
            "success": False,
            "message": "Please provide a valid order ID."
        }

    # 2. Validate return reason
    if not isinstance(return_reason, str) or not return_reason.strip():
        return {
            "success": False,
            "message": "Please provide a return reason."
        }

    return_reason = return_reason.strip()

    if len(return_reason) > 255:
        return {
            "success": False,
            "message": "Return reason must not exceed 255 characters."
        }

    # 3. Check return eligibility
    eligibility = check_return_eligibility(order_id)

    if not eligibility["eligible"]:
        return {
            "success": False,
            "message": eligibility["reason"],
            "eligibility": eligibility
        }

    connection = None
    cursor = None

    try:

        # 4. Connect to MySQL
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # 5. Lock the order so two submissions cannot both insert,
        #    then check for a request that is still in effect.
        cursor.execute(
            "SELECT order_id FROM orders WHERE order_id = %s FOR UPDATE",
            (order_id,)
        )
        cursor.fetchone()

        cursor.execute(
            """
            SELECT request_id
            FROM return_requests
            WHERE order_id = %s
              AND request_status NOT IN ('Rejected', 'Cancelled')
            LIMIT 1
            FOR UPDATE
            """,
            (order_id,)
        )

        existing_request = cursor.fetchone()

        if existing_request:

            return {
                "success": False,
                "message": "A return request already exists for this order.",
                "request_id": existing_request["request_id"]
            }

        # 6. Insert return request
        query = """
            INSERT INTO return_requests
            (
                order_id,
                return_reason,
                request_date,
                request_status
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                order_id,
                return_reason,
                date.today(),
                "Pending"
            )
        )

        # Store generated request ID
        request_id = cursor.lastrowid

        # 7. Commit transaction
        connection.commit()

        # 8. Return confirmed result
        return {
            "success": True,
            "message": "Return request submitted successfully.",
            "request_id": request_id,
            "order_id": order_id,
            "return_reason": return_reason,
            "request_status": "Pending",
            "eligibility": eligibility
        }

    except Exception as e:

        if connection:
            connection.rollback()

        print("Return request error:", e)

        return {
            "success": False,
            "message": "Unable to submit return request. Please try again."
        }

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()
