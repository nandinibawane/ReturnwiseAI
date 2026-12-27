def detect_recovery_request(user_message):
    message = user_message.lower().replace("\u2019", "'").strip()

    recovery_phrases = [
        "i don't know",
        "don't know",
        "dont know",
        "dont remember",
        "don't remember",
        "cant find",
        "can't find",
        "i do not know",
        "i can't remember",
        "i cannot remember",
        "i can't find it",
        "i cannot find it",
        "i don't have it",
        "not sure",
        "i am not sure",
        "i'm not sure"
    ]

    for phrase in recovery_phrases:
        if phrase in message:
            return True

    return False

def get_recovery_message(context):

    recovery_messages = {
        "order_id": (
            "No problem! You can find your Order ID in your order "
            "confirmation email or in the My Orders section. "
            "You can also try searching using your registered email."
        ),

        "purchase_date": (
            "You can usually find your purchase date in your order history "
            "or order confirmation email. An approximate date is also helpful."
        ),

        "invoice": (
            "You can find your invoice in the order details section. "
            "Look for an option such as Download Invoice."
        ),

        "refund_status": (
            "You can check your refund status in the order details or "
            "refund history section."
        ),

        "payment_id": (
            "You can find your payment reference or transaction ID in "
            "your bank statement, UPI app, or payment confirmation message."
        ),

        "product_issue": (
            "That's okay! You can describe the problem in your own words. "
            "For example, tell us whether the product is damaged, not working, "
            "or missing any parts."
        )
    }

    return recovery_messages.get(
        context,
        "No problem! Please share any other details you remember. "
        "I'll try to help you."
    )


def handle_recovery_request(user_message, context):

    if detect_recovery_request(user_message):

        return {
            "recovery_needed": True,
            "context": context,
            "response": get_recovery_message(context)
        }

    return {
        "recovery_needed": False,
        "context": context,
        "response": None
    }
