
from backend.database import get_db_connection

#extract terms from user complaint so join tables

def get_order_details(order_id):

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            o.order_id,
            c.cust_name,
            c.email,
            p.product_name,
            p.category,
            p.price,
            o.quantity,
            o.order_date,
            o.delivery_date,
            o.order_status,
            o.payment_status

        FROM orders o

        JOIN customers c
            ON o.cust_id = c.cust_id

        JOIN products p
            ON o.product_id = p.product_id

        WHERE o.order_id = %s
    """

    cursor.execute(query, (order_id,))

    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return result


# Test the function
order = get_order_details(3)

if order:
    print("Order Found!")
    for key, value in order.items():
        print(f"{key}: {value}")
else:
    print("Order not found!")
