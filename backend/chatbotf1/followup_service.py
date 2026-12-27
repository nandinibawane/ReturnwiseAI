
# Follow-up questions for each complaint category

followup_questions = {

    "Product Issues": {
        "question": "What problem are you facing with the product?",
        "options": [
            "The product arrived damaged.",
            "The product is defective or not working.",
            "I received the wrong product.",
            "The product is missing some parts.",
            "Something else."
        ]
    },

    "Delivery Issues": {
        "question": "What happened with your delivery?",
        "options": [
            "It says delivered, but I haven't received it.",
            "It is still on the way.",
            "The delivery is delayed.",
            "I haven't received any tracking updates.",
            "I don't know."
        ]
    },

    "Refund Issues": {
        "question": "What is the current situation with your refund?",
        "options": [
            "I requested a refund, but haven't received the money.",
            "My return was completed, but the refund hasn't arrived.",
            "I cancelled my order and am waiting for a refund.",
            "I haven't requested a refund yet.",
            "I don't know the refund status."
        ]
    },

    "Return Requests": {
        "question": "What is the current situation with your return?",
        "options": [
            "I want to return a product I received.",
            "I requested a return, but no one has collected it.",
            "My return pickup was completed, but the status hasn't updated.",
            "My return request was rejected.",
            "I want to check return eligibility.",
            "I don't know the return status."
        ]
    },

    "Order Management": {
        "question": "What would you like to do with your order?",
        "options": [
            "Cancel my order.",
            "Change my order details.",
            "Change the delivery address.",
            "Check my order status.",
            "Something else."
        ]
    },

    "Payment Issues": {
        "question": "What happened with your payment?",
        "options": [
            "My payment failed.",
            "Money was deducted, but my order was not confirmed.",
            "I was charged twice.",
            "I want to know my payment status.",
            "Something else."
        ]
    },

    "Account & Security": {
        "question": "What problem are you facing with your account?",
        "options": [
            "I cannot log in.",
            "I forgot my password.",
            "I cannot access my account.",
            "I want to update my account details.",
            "Something else."
        ]
    },

    "Invoice & Billing": {
        "question": "What do you need help with regarding your bill?",
        "options": [
            "I need an invoice.",
            "My invoice has incorrect details.",
            "The amount on my bill is incorrect.",
            "I cannot download my invoice.",
            "Something else."
        ]
    },

    "Customer Service": {
        "question": "What assistance do you need?",
        "options": [
            "I want to speak with customer support.",
            "I need help with an existing complaint.",
            "I want an update on my support request.",
            "Something else."
        ]
    },

    "General / Other": {
        "question": "Could you explain your issue a little more?",
        "options": [
            "It is related to an existing order.",
            "It is related to a product.",
            "It is related to my account.",
            "It is something else."
        ]
    }
}

def process_followup_answer(intent, answer):

    if intent == "Delivery Issues":

        if answer == "It says delivered, but I haven't received it.":
            return {
                "intent": intent,
                "action": "INVESTIGATE_DELIVERY",
                "response": "I'll check the delivery information for your order."
            }

        elif answer == "It is still on the way.":
            return {
                "intent": intent,
                "action": "CHECK_ORDER_STATUS",
                "response": "I'll check the latest order status."
            }

        elif answer == "The delivery is delayed.":
            return {
                "intent": intent,
                "action": "CHECK_DELIVERY_DELAY",
                "response": "I'll check the delivery delay information."
            }

        elif answer == "I haven't received any tracking updates.":
            return {
                "intent": intent,
                "action": "CHECK_TRACKING",
                "response": "I'll check the available tracking information."
            }

        elif answer == "I don't know.":
            return {
                "intent": intent,
                "action": "REQUEST_ORDER_ID",
                "response": "Please share your order ID so I can check your delivery."
            }
    elif intent == "Refund Issues":

        if answer == "I requested a refund, but haven't received the money.":
            action = "CHECK_REFUND_STATUS"

        elif answer == "My return was completed, but the refund hasn't arrived.":
            action = "CHECK_RETURN_REFUND"

        elif answer == "I cancelled my order and am waiting for a refund.":
            action = "CHECK_CANCELLATION_REFUND"

        elif answer == "I haven't requested a refund yet.":
            action = "CHECK_REFUND_ELIGIBILITY"

        elif answer == "I don't know the refund status.":
            action = "REQUEST_ORDER_ID"

        else:
            action = "CLARIFY"

        return {
            "intent": intent,
            "action": action,
            "response": "I'll help you check your refund information."
        }       


    elif intent == "Return Requests":

        if answer == "I want to return a product I received.":
            action = "CHECK_RETURN_ELIGIBILITY"

        elif answer == "I requested a return, but no one has collected it.":
            action = "CHECK_RETURN_PICKUP"

        elif answer == "My return pickup was completed, but the status hasn't updated.":
            action = "CHECK_RETURN_STATUS"

        elif answer == "My return request was rejected.":
            action = "CHECK_RETURN_REJECTION"

        elif answer == "I want to check return eligibility.":
            action = "CHECK_RETURN_ELIGIBILITY"

        elif answer == "I don't know the return status.":
            action = "REQUEST_ORDER_ID"

        else:
            action = "CLARIFY"

        return {
            "intent": intent,
            "action": action,
            "response": "I'll help you check your return information."
        } 

    elif intent == "Order Management":

        if answer == "Cancel my order.":
            action = "CANCEL_ORDER"

        elif answer == "Change my order details.":
            action = "MODIFY_ORDER"

        elif answer == "Change the delivery address.":
            action = "UPDATE_DELIVERY_ADDRESS"

        elif answer == "Check my order status.":
            action = "CHECK_ORDER_STATUS"

        else:
            action = "CLARIFY"

        return {
            "intent": intent,
            "action": action,
            "response": "I'll help you with your order."
        }    


    elif intent == "Payment Issues":

        if answer == "My payment failed.":
            return {
                "intent": intent,
                "action": "CHECK_PAYMENT_STATUS",
                "response": "I'll help you check your payment status."
            }

        elif answer == "Money was deducted, but my order was not confirmed.":
            return {
                "intent": intent,
                "action": "CHECK_DEDUCTED_PAYMENT",
                "response": "I'll help you investigate the deducted payment."
            }

        elif answer == "I was charged twice.":
            return {
                "intent": intent,
                "action": "CHECK_DUPLICATE_PAYMENT",
                "response": "I'll help you check the duplicate charge."
            }

        elif answer == "I want to know my payment status.":
            return {
                "intent": intent,
                "action": "CHECK_PAYMENT_STATUS",
                "response": "I'll help you check your payment information."
            }

        elif answer == "Something else.":
            return {
                "intent": intent,
                "action": "CLARIFY",
                "response": "Could you explain your payment issue a little more?"
            }

    elif intent == "Product Issues":

        if answer == "The product arrived damaged.":
            return {
                "intent": intent,
                "action": "REPORT_DAMAGED_PRODUCT",
                "response": "I'm sorry your product arrived damaged. I'll help you report this issue."
            }

        elif answer == "The product is defective or not working.":
            return {
                "intent": intent,
                "action": "REPORT_DEFECTIVE_PRODUCT",
                "response": "I'll help you report the defective product."
            }

        elif answer == "I received the wrong product.":
            return {
                "intent": intent,
                "action": "REPORT_WRONG_PRODUCT",
                "response": "I'll help you report the incorrect product."
            }

        elif answer == "The product is missing some parts.":
            return {
                "intent": intent,
                "action": "REPORT_MISSING_PARTS",
                "response": "I'll help you report the missing parts."
            }

        elif answer == "Something else.":
            return {
                "intent": intent,
                "action": "CLARIFY",
                "response": "Could you describe the product problem in a little more detail?"
            }


    elif intent == "Account & Security":

        if answer == "I cannot log in.":
            return {
                "intent": intent,
                "action": "LOGIN_ASSISTANCE",
                "response": "I'll help you troubleshoot your login problem."
            }

        elif answer == "I forgot my password.":
            return {
                "intent": intent,
                "action": "PASSWORD_RESET",
                "response": "I'll guide you through resetting your password."
            }

        elif answer == "I cannot access my account.":
            return {
                "intent": intent,
                "action": "ACCOUNT_ACCESS_HELP",
                "response": "I'll help you troubleshoot your account access."
            }

        elif answer == "I want to update my account details.":
            return {
                "intent": intent,
                "action": "UPDATE_ACCOUNT_DETAILS",
                "response": "I'll guide you through updating your account details."
            }

        elif answer == "Something else.":
            return {
                "intent": intent,
                "action": "CLARIFY",
                "response": "Could you explain your account-related problem in more detail?"
            }  

    elif intent == "Invoice & Billing":

        if answer == "I need an invoice.":
            return {
                "intent": intent,
                "action": "GENERATE_INVOICE",
                "response": "I'll help you find your order invoice."
            }

        elif answer == "My invoice has incorrect details.":
            return {
                "intent": intent,
                "action": "REPORT_INCORRECT_INVOICE",
                "response": "I'll help you report the incorrect invoice details."
            }

        elif answer == "The amount on my bill is incorrect.":
            return {
                "intent": intent,
                "action": "REPORT_BILLING_DISCREPANCY",
                "response": "I'll help you investigate the billing discrepancy."
            }

        elif answer == "I cannot download my invoice.":
            return {
                "intent": intent,
                "action": "INVOICE_DOWNLOAD_HELP",
                "response": "I'll help you with downloading your invoice."
            }

        elif answer == "Something else.":
            return {
                "intent": intent,
                "action": "CLARIFY",
                "response": "Could you explain your invoice or billing problem in more detail?"
            }  

    elif intent == "General / Other":

        if answer == "It is related to an existing order.":
            return {
                "intent": intent,
                "action": "IDENTIFY_ORDER_ISSUE",
                "response": "I'll help you identify the problem with your order."
            }

        elif answer == "It is related to a product.":
            return {
                "intent": intent,
                "action": "IDENTIFY_PRODUCT_ISSUE",
                "response": "I'll help you understand the problem with your product."
            }

        elif answer == "It is related to my account.":
            return {
                "intent": intent,
                "action": "IDENTIFY_ACCOUNT_ISSUE",
                "response": "I'll help you identify your account-related problem."
            }

        elif answer == "It is something else.":
            return {
                "intent": intent,
                "action": "CLARIFY",
                "response": "Could you describe what you need help with?"
            }

    return {
        "intent": intent,
        "action": "CLARIFY",
        "response": "Could you please provide a little more information?"
    }
