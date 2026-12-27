
CLARIFICATION_QUESTIONS = {
    "Product Issues": {
        "question": "What problem are you experiencing with the product?",
        "options": [
            "Product arrived damaged",
            "Product is defective or not working",
            "Wrong product received",
            "Product quality issue"
        ]
    },

    "Delivery Issues": {
        "question": "What is happening with your delivery?",
        "options": [
            "Order is delayed",
            "Tracking status is incorrect",
            "Order shows delivered but not received",
            "Delivery address issue"
        ]
    },

    "Refund Issues": {
        "question": "What is the issue with your refund?",
        "options": [
            "Returned product but refund not received",
            "Refund is delayed",
            "Refund amount is incorrect",
            "Want to check refund status"
        ]
    },

    "Return Requests": {
        "question": "What would you like to do with your product?",
        "options": [
            "Request a product return",
            "Already arranged a return",
            "Need help with return pickup",
            "Want to know return eligibility"
        ]
    },

    "Order Management": {
        "question": "What would you like to do with your order?",
        "options": [
            "Cancel my order",
            "Change my order",
            "Check my order status",
            "Something else"
        ]
    },

    "Payment Issues": {
        "question": "What payment problem are you facing?",
        "options": [
            "Payment failed",
            "Charged twice",
            "Payment deducted but order not confirmed",
            "Need help with payment options"
        ]
    },

    "Account & Security": {
        "question": "What issue are you facing with your account?",
        "options": [
            "Unable to log in",
            "Forgot password",
            "Account access or security concern",
            "Want to update account details"
        ]
    },

    "Invoice & Billing": {
        "question": "What do you need help with regarding billing?",
        "options": [
            "Need an invoice",
            "Invoice details are incorrect",
            "Billing amount is incorrect",
            "Unable to download invoice"
        ]
    },

    "Customer Service": {
        "question": "What kind of customer support do you need?",
        "options": [
            "Follow up on an existing complaint",
            "Need help with an unresolved issue",
            "Want to speak to customer support",
            "Something else"
        ]
    },

    "General / Other": {
        "question": "Which area best describes your issue?",
        "options": [
            "Product",
            "Delivery",
            "Payment",
            "Order",
            "Something else"
        ]
    }
}


def get_clarification_question(
    user_message: str,
    possible_intent: str = None
):

    if possible_intent in CLARIFICATION_QUESTIONS:
        return CLARIFICATION_QUESTIONS[possible_intent]

    return {
        "question": "Could you tell me a little more about the issue?",
        "options": [
            "Product problem",
            "Delivery problem",
            "Payment problem",
            "Order problem",
            "Something else"
        ]
    }
