from backend.chatbotf1.conversation_service import set_waiting_for_order


def generate_response(intent: str, session_id: str):
    if intent in [
        "Delivery Issues",
        "Return Requests",
        "Refund Issues",
        "Payment Issues",
        "Order Management"
    ]:
        set_waiting_for_order(session_id, intent)

    responses = {
        "Delivery Issues": "Please enter your order ID so I can check your delivery details.",
        "Return Requests": "Please enter your order ID so I can check your return eligibility.",
        "Refund Issues": "Please enter your order ID so I can check your refund status.",
        "Payment Issues": "Please enter your order ID so I can check your payment details.",
        "Order Management": "Please enter your order ID so I can check your order details.",
        "Product Issues": "Please describe the product issue you are facing.",
        "Account & Security": "Please describe the account or security issue you are facing.",
        "Invoice & Billing": "Please describe your invoice or billing issue.",
        "Customer Service": "Please explain how I can help you.",
        "General / Other": "Please provide more details about your issue."
    }

    return responses.get(intent, "Please provide more details about your issue.")
