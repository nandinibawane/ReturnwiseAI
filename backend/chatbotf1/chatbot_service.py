import re
from chatbotf1.cancellation_service import (
    check_cancellation_eligibility,
    cancel_order
)

from chatbotf1.intent_service import detect_intent

from chatbotf1.clarification_service import get_clarification_question

from chatbotf1.llm_service import (
    generate_followup_question,
    generate_contextual_followup,
    analyze_customer_message,
    generate_conversational_response,
    generate_clarification_question
)

from chatbotf1.conversation_service import (
    set_waiting_for_order,
    get_waiting_for,
    update_waiting_for,
    start_clarification,
    add_clarification_answer,
    get_clarification_data,
    clear_conversation,
    start_category_selection,
    start_llm_conversation,
    add_llm_message,
    get_llm_conversation,
    start_bank_confirmation,
    get_bank_confirmation_data,
    start_order_cancellation,
    start_cancellation_confirmation,
    get_cancellation_data,
    mark_bank_digits_matched,
    start_order_selection,
    get_order_selection_data,
    validate_selected_order,
    update_llm_intent,
    record_bank_attempt
)

from chatbotf1.bank_service import (
    get_customer_bank_account,
    verify_customer_bank_account
)

from chatbotf1.recovery_service import (
    handle_recovery_request,
    get_recovery_message
)

from chatbotf1.customer_service import get_customer_orders


# -----------------------------------------
# INTENT CATEGORIES
# -----------------------------------------

INTENT_CATEGORIES = [
    "Product Issues",
    "Delivery Issues",
    "Refund Issues",
    "Return Requests",
    "Order Management",
    "Payment Issues",
    "Account & Security",
    "Invoice & Billing",
    "Customer Service",
    "General / Other"
]

ORDER_REQUIRED_INTENTS = [
    "Delivery Issues",
    "Return Requests",
    "Refund Issues",
    "Payment Issues",
    "Order Management"
]

PRODUCT_OPTIONS = [
    "Return the product",
    "Request a replacement",
    "Report the issue"
]



def get_intent_clarification(
    user_message,
    possible_intent=None,
    answers=None
):

    history = (answers or {}).get("history", [])

    question = generate_clarification_question(history) if history else None

    if question:
        return {"question": question, "options": []}

    question_data = get_clarification_question(
        user_message,
        possible_intent
    )

    # Never show the same fixed question twice.
    if any(m["content"] == question_data["question"] for m in history):
        question_data = get_clarification_question(user_message)

    return {
        "question": question_data["question"],
        "options": question_data["options"]
    }
# -----------------------------------------
# UNDERSTAND CUSTOMER INPUT USING GEMINI
# -----------------------------------------

def get_understood_message(user_message, context=None):

    result = analyze_customer_message(
        user_message,
        current_context=context
    )

    if not result:
        return {
            "corrected_message": user_message,
            "meaning": user_message,
            "is_recovery_request": False,
            "recovery_context": None
        }

    return result


# -----------------------------------------
# DETECT ORDER CANCELLATION REQUEST
# -----------------------------------------

def is_cancellation_request(message: str):

    message = message.lower().replace("\u2019", "'").strip()

    # "Don't cancel my order" must not start a cancellation.
    if any(
        phrase in message
        for phrase in ["don't cancel", "do not cancel", "dont cancel"]
    ):
        return False

    cancellation_phrases = [
        "cancel my order",
        "cancel the order",
        "cancel this order",
        "cancel my purchase",
        "cancel the purchase",
        "i want to cancel",
        "please cancel",
        "cancel my recent order",
        "i don't want this order",
        "i do not want this order",
        "stop my order"
    ]

    return any(
        phrase in message
        for phrase in cancellation_phrases
    ) or bool(
        re.search(r"\bcancel (\w+ ){0,3}order\b", message)
        and "return" not in message
    )


# -----------------------------------------
# GENERATE INITIAL RESPONSE
# -----------------------------------------

def generate_response(
    intent: str,
    session_id: str,
    customer_message: str
):

    start_llm_conversation(
        session_id,
        intent,
        customer_message
    )

    # Step 1: Ask for order ID when required.
    if intent in ORDER_REQUIRED_INTENTS:

        set_waiting_for_order(session_id, intent)

        response = (
            "Please provide your order ID so I can "
            "check the relevant details."
        )

    # Step 2: Ask what help the customer needs.
    elif intent == "Product Issues":

        response = (
            "I understand you're facing a product issue. "
            "Would you like to return the product, request "
            "a replacement, or simply report the issue?"
        )

    else:

        response = (
            f"I understand you're facing an issue related to "
            f"{intent.lower()}. What would you like me to help "
            "you with?"
        )

    add_llm_message(
        session_id,
        "assistant",
        response
    )

    return response


# -----------------------------------------
# FIND CUSTOMER ORDERS USING EMAIL
# -----------------------------------------

def find_customer_orders_by_email(email: str):

    orders = get_customer_orders(email)

    if orders is None:

        return {
            "success": False,
            "response": (
                "I can't access your orders right now. "
                "Please try again later."
            )
        }

    if not orders:

        return {
            "success": False,
            "response": (
                "I couldn't find any orders associated "
                "with that email address."
            )
        }

    order_list = []

    for order in orders:

        order_list.append({
            "order_id": order["order_id"],
            "product_id": order["product_id"],
            "product_name": order["product_name"],
            "order_status": order["order_status"]
        })

    return {
        "success": True,
        "orders": order_list,
        "response": (
            "I found your orders. Please select the "
            "order related to your issue."
        )
    }


# -----------------------------------------
# HANDLE GEMINI FOLLOW-UP REPLIES
# -----------------------------------------


def detect_product_action(*messages):

    for message in messages:

        text = str(message).lower().replace("\u2019", "'")

        # Drop what the customer says they do NOT want.
        text = re.sub(
            r"\b(don't|dont|do not|not)\s+(want\s+)?(to\s+|a\s+|an\s+)?"
            r"(return|replace|replacement|exchange|report)\w*",
            "",
            text
        )

        if re.search(r"\b(replace|replacement|exchange)", text):
            return "replacement"

        if re.search(r"\b(return|send (it )?back|give (it )?back)", text):
            return "return"

        if re.search(r"\b(report|complain|just inform)", text):
            return "report"

    return None


def handle_llm_followup_reply(
    session_id: str,
    user_message: str
):

    conversation = get_llm_conversation(session_id)

    if not conversation:
        return {
            "status": "error",
            "response": "Please start a new conversation."
        }

    # Preserve original customer input.
    add_llm_message(
        session_id,
        "user",
        user_message
    )

    intent = conversation.get("intent") or "General / Other"
    history = conversation.get("history", [])
    collected_info = conversation.setdefault("collected_info", {})

    # Understand customer reply using Gemini.
    understanding = get_understood_message(
        user_message,
        {
            "intent": intent,
            "conversation_history": history,
            "collected_info": collected_info,
            "waiting_for": conversation.get("waiting_for")
        }
    )

    understood_message = understanding.get("meaning", user_message)

    result = {
        "status": "success",
        "intent": intent,
        "understood_message": understood_message
    }

    action = (
        detect_product_action(user_message, understood_message)
        if intent == "Product Issues"
        else None
    )

    if action == "return":

        conversation["requested_action"] = "return"

        # Preserve the customer's original refund requirement.
        if intent == "Refund Issues":
            conversation["requested_resolution"] = "refund"

            set_waiting_for_order(
                session_id,
                "Return Requests"
            )

            result["intent"] = "Return Requests"

            response = (
                "Sure! I can help you return the product. "
                "Please provide your order ID."
            )

    elif action == "replacement":

        conversation["requested_action"] = action
        set_waiting_for_order(session_id, intent)

        response = (
            "Replacements aren't processed automatically yet. "
            "Please provide your order ID so the details can be checked."
        )

    elif action == "report":

        conversation["requested_action"] = action
        set_waiting_for_order(session_id, intent)

        response = (
            "Please provide your order ID so I can register "
            "a support ticket."
        )

    else:

        # Has the customer moved on to a different problem?
        prediction = detect_intent(understood_message)
        new_intent = prediction.get("intent")

        if (
            not prediction.get("needs_clarification")
            and new_intent in ORDER_REQUIRED_INTENTS
            and new_intent != intent
        ):

            set_waiting_for_order(session_id, new_intent)
            result["intent"] = new_intent

            response = (
                "Please provide your order ID so I can "
                "check the relevant details."
            )

        elif intent == "Product Issues":

            response = (
                "Would you like to return the product, request "
                "a replacement, or report the issue?"
            )

            result["options"] = PRODUCT_OPTIONS

        else:

            response = generate_conversational_response(
                intent,
                history,
                user_message,
                understood_message,
                collected_info
            ) or (
                "I can't complete this request in the chat yet. "
                "Please contact customer support."
            )

    add_llm_message(
        session_id,
        "assistant",
        response
    )

    result["response"] = response

    return result


# -----------------------------------------
# START BANK CONFIRMATION WORKFLOW
# -----------------------------------------

def begin_bank_confirmation(
    session_id: str,
    order_id: int
):

    account = get_customer_bank_account(order_id)

    if not account:

        return {
            "status": "bank_account_not_found",
            "response": (
                "I couldn't find registered bank details "
                "for this order. Please contact customer support."
            )
        }

    customer_id = account["cust_id"]

    if account["bank_account_verified"]:

        return {
            "status": "bank_already_verified",
            "response": (
                "Your bank account is already marked as verified "
                "in our records."
            )
        }

    start_bank_confirmation(
        session_id,
        order_id,
        customer_id
    )

    return {
        "status": "bank_digits_required",
        "response": (
            "To continue, please enter the last four digits "
            "of the bank account registered with your order."
        )
    }


# -----------------------------------------
# HANDLE BANK DIGITS
# -----------------------------------------

def handle_bank_digits(
    session_id: str,
    user_message: str
):

    confirmation = get_bank_confirmation_data(session_id)

    if not confirmation:

        return {
            "status": "error",
            "response": "Bank confirmation session not found."
        }

    entered_digits = user_message.strip()

    if (
        len(entered_digits) != 4
        or not entered_digits.isdigit()
    ):

        return {
            "status": "bank_digits_required",
            "response": (
                "Please enter exactly four numeric digits "
                "from your registered bank account."
            )
        }

    order_id = confirmation["order_id"]

    account = get_customer_bank_account(order_id)

    if not account:

        update_waiting_for(
            session_id,
            "llm_followup"
        )

        return {
            "status": "bank_account_not_found",
            "response": (
                "I couldn't retrieve your registered bank details. "
                "Please contact customer support."
            )
        }

    registered_digits = str(
        account["account_last_four"]
    ).strip()

    if entered_digits != registered_digits:

        if record_bank_attempt(session_id) >= 3:

            update_waiting_for(
                session_id,
                "llm_followup"
            )

            return {
                "status": "bank_digits_locked",
                "response": (
                    "Too many incorrect attempts. "
                    "Please contact customer support."
                )
            }

        return {
            "status": "bank_digits_mismatch",
            "response": (
                "The last four digits do not match our registered "
                "details. Please try again or contact customer support."
            )
        }

    mark_bank_digits_matched(session_id)

    return {
        "status": "bank_confirmation_required",
        "response": (
            f"The digits match the registered bank account ending "
            f"in {registered_digits}. Are these details correct? "
            "Please reply Yes or No."
        )
    }


# -----------------------------------------
# HANDLE BANK ACCOUNT CONFIRMATION
# -----------------------------------------

def handle_bank_confirmation(
    session_id: str,
    user_message: str
):

    confirmation = get_bank_confirmation_data(session_id)

    if not confirmation:

        return {
            "status": "error",
            "response": "Bank confirmation session not found."
        }

    if not confirmation.get("bank_digits_matched"):

        return {
            "status": "error",
            "response": (
                "Please complete bank digit verification first."
            )
        }

    answer = user_message.strip().lower().rstrip(".!")

    if answer in [
        "yes",
        "yes correct",
        "yes, correct",
        "correct",
        "yeah",
        "y"
    ]:

        customer_id = confirmation["customer_id"]

        updated = verify_customer_bank_account(customer_id)

        if updated:

            update_waiting_for(
                session_id,
                "llm_followup"
            )

            return {
                "status": "success",
                "response": (
                    "Thank you! Your bank account confirmation "
                    "has been recorded in our system."
                )
            }

        return {
            "status": "error",
            "response": (
                "Unable to update bank account verification. "
                "Please try again or contact customer support."
            )
        }

    elif answer in [
        "no",
        "no incorrect",
        "incorrect",
        "not correct",
        "no, incorrect",
        "n"
    ]:

        update_waiting_for(
            session_id,
            "llm_followup"
        )

        return {
            "status": "confirmation_failed",
            "response": (
                "The bank account confirmation was not completed. "
                "Please contact customer support if your registered "
                "bank details need to be updated."
            )
        }

    return {
        "status": "waiting_for_confirmation",
        "response": (
            "Please reply Yes if the account details are correct, "
            "or No if they are incorrect."
        )
    }


# -----------------------------------------
# ORDER ID STEP HELPERS
# -----------------------------------------

def extract_order_id(message: str):

    # Accepts "6", "#6", "order 6" and "order id: 6."
    match = re.fullmatch(
        r"\s*(?:(?:my\s+)?order(?:\s*id)?(?:\s+is)?\s*:?\s*)?#?\s*(\d+)\s*[.!]?\s*",
        message,
        re.IGNORECASE
    )

    return int(match.group(1)) if match else None


def is_stop_request(message: str):

    text = message.lower().replace("\u2019", "'").strip(" .!")

    return bool(re.fullmatch(
        r"(no[, ]+)?(never ?mind|leave it|forget it|stop|exit|"
        r"go back|no thanks|not now|no)",
        text
    ))


def leave_order_step(session_id: str, message: str):
    """Let the customer stop, or change topic, while an ID is awaited."""

    conversation = get_llm_conversation(session_id)

    if conversation is None:
        return None

    if is_stop_request(message):

        response = "No problem. What else can I help you with?"
        update_waiting_for(session_id, "llm_followup")
        conversation["intent"] = "General / Other"
        result = {"status": "step_cancelled", "response": response}

    else:

        prediction = detect_intent(message)
        intent = prediction.get("intent")

        if (
            prediction.get("needs_clarification")
            or intent == conversation.get("intent")
            or intent not in ORDER_REQUIRED_INTENTS + ["Product Issues"]
        ):
            return None

        if intent == "Product Issues":
            conversation["intent"] = intent
            update_waiting_for(session_id, "llm_followup")
            response = (
                "Would you like to return the product, request "
                "a replacement, or report the issue?"
            )
        else:
            set_waiting_for_order(session_id, intent)
            response = "Please provide your order ID."

        result = {
            "status": "intent_detected",
            "intent": intent,
            "response": response,
            "options": PRODUCT_OPTIONS if intent == "Product Issues" else []
        }

    conversation.pop("requested_action", None)
    add_llm_message(session_id, "user", message)
    add_llm_message(session_id, "assistant", response)

    return result


# -----------------------------------------
# HANDLE CUSTOMER REPLIES
# -----------------------------------------

def handle_customer_reply(
    session_id: str,
    user_message: str
):

    context = get_waiting_for(session_id)

    # A customer can ask to cancel at any point before a confirmation step.
    if (
        context in ["llm_followup", "order_id", "clarification",
                    "category_selection"]
        and is_cancellation_request(user_message)
    ):

        start_order_cancellation(session_id, user_message)

        number = re.search(r"\b\d+\b", user_message)

        if number:
            return handle_cancellation_order_id(session_id, number.group())

        return {
            "status": "cancellation_order_id_required",
            "intent": "Order Management",
            "response": "Sure! Please provide your order ID."
        }

    # CATEGORY SELECTION
    if context == "category_selection":

        return handle_category_selection(
            session_id,
            user_message
        )

    # ORDER CANCELLATION
    if context == "cancellation_order_id":

        return handle_cancellation_order_id(
            session_id,
            user_message
        )

    if context == "cancellation_confirmation":

        return handle_cancellation_confirmation(
            session_id,
            user_message
        )

    # BANK VERIFICATION
    if context == "bank_digits":

        return handle_bank_digits(
            session_id,
            user_message
        )

    if context == "bank_confirmation":

        return handle_bank_confirmation(
            session_id,
            user_message
        )

    # INTENT CLARIFICATION
    if context == "clarification":

        return handle_clarification_reply(
            session_id,
            user_message
        )

    # GEMINI FOLLOW-UP
    if context == "llm_followup":

        return handle_llm_followup_reply(
            session_id,
            user_message
        )

    # EMAIL-BASED ORDER LOOKUP
    if context == "email":

        email = user_message.strip()

        if (
            "@" not in email
            or "." not in email
            or email.startswith("@")
            or email.endswith("@")
        ):

            return {
                "status": "email_required",
                "response": (
                    "Please enter a valid email address, "
                    "such as customer@gmail.com."
                ),
                "recovery_needed": True
            }

        result = find_customer_orders_by_email(email)

        if not result["success"]:

            return {
                "status": "email_orders_not_found",
                "response": result["response"],
                "recovery_needed": True
            }

        start_order_selection(
            session_id,
            result["orders"]
        )

        return {
            "status": "order_selection_required",
            "response": result["response"],
            "orders": result["orders"],
            "recovery_needed": False
        }

    # ORDER SELECTION
    if context == "order_selection":

        try:

            selected_order_id = int(user_message.strip())

            if selected_order_id <= 0:
                raise ValueError

        except (ValueError, TypeError):

            selection_data = get_order_selection_data(session_id)

            if not selection_data:

                return {
                    "status": "error",
                    "response": (
                        "Your order selection session has expired. "
                        "Please provide your registered email again."
                    )
                }

            return {
                "status": "order_selection_required",
                "response": (
                    "Please select a valid numeric order ID "
                    "from the displayed list."
                ),
                "orders": selection_data["matched_orders"]
            }

        is_valid = validate_selected_order(
            session_id,
            selected_order_id
        )

        if not is_valid:

            selection_data = get_order_selection_data(session_id)

            if not selection_data:

                return {
                    "status": "error",
                    "response": (
                        "Your order selection session has expired. "
                        "Please provide your registered email again."
                    )
                }

            return {
                "status": "order_selection_required",
                "response": (
                    "That order does not belong to the list "
                    "of orders found. Please select one of the "
                    "displayed orders."
                ),
                "orders": selection_data["matched_orders"]
            }

        return {
            "status": "order_selected",
            "order_id": selected_order_id,
            "response": (
                f"You selected Order #{selected_order_id}. "
                "I'll now check its details."
            )
        }

    # NO ACTIVE CONVERSATION
    if context is None:

        return {
            "status": "no_active_conversation",
            "response": "Please tell me how I can help you."
        }

    # GEMINI-BASED RECOVERY UNDERSTANDING
    understanding = get_understood_message(
        user_message,
        context
    )

    print("CUSTOMER MESSAGE:", user_message)
    print("CURRENT CONTEXT:", context)
    print("GEMINI UNDERSTANDING:", understanding)

    is_recovery = (
        understanding.get("is_recovery_request", False)
        and understanding.get("recovery_context") == context
    )

    # Python recovery detection remains as fallback.
    if not is_recovery:

        recovery_result = handle_recovery_request(
            user_message,
            context
        )

        is_recovery = recovery_result.get(
            "recovery_needed",
            False
        )

    if is_recovery:

        if context == "order_id":

            update_waiting_for(
                session_id,
                "email"
            )

            return {
                "status": "email_required",
                "response": (
                    "No problem! Please enter your registered "
                    "email address so I can find your orders."
                ),
                "recovery_needed": True
            }

        return {
            "response": get_recovery_message(context),
            "recovery_needed": True
        }

    if context == "order_id" and not user_message.strip().isdigit():

        switched = leave_order_step(session_id, user_message)

        if switched:
            return switched

        return {
            "status": "order_id_required",
            "response": "Please enter your numeric order ID."
        }

    return {
        "response": (
            "Thank you! I'll use this information "
            "to continue."
        ),
        "recovery_needed": False
    }


# -----------------------------------------
# START CHATBOT
# -----------------------------------------

def start_chatbot(
    user_message,
    session_id
):

    # STEP 1: Gemini understands every customer input.
    understanding = get_understood_message(user_message)

    understood_message = understanding.get(
        "meaning",
        user_message
    )

    print("Original message:", user_message)
    print("Understood message:", understood_message)

    # STEP 2: Handle cancellation requests.
    if is_cancellation_request(understood_message):

        start_order_cancellation(
            session_id,
            user_message
        )

        return {
            "status": "cancellation_order_id_required",
            "intent": "Order Management",
            "response": (
                "Sure! I can help you cancel your order. "
                "Please provide your order ID so I can "
                "check its cancellation eligibility."
            )
        }

    # STEP 3: ML intent classification.
    result = detect_intent(understood_message)

    print("ML prediction:", result)

    confidence = result["confidence"]

    # STEP 4: Check confidence threshold.
    if (
        result.get("needs_clarification", False)
        or confidence < 0.60
    ):

        start_clarification(
            session_id,
            user_message
        )

        clarification = get_intent_clarification(
            understood_message,
            result.get("possible_intent"),
            get_clarification_data(session_id)
        )

        add_llm_message(session_id, "assistant", clarification["question"])

        return {
            "status": "clarification_required",
            "response": clarification["question"],
            "options": clarification["options"],
            "confidence": confidence
        }

    # STEP 5: Intent identified.
    intent = result["intent"]

    response = generate_response(
        intent,
        session_id,
        user_message
    )

    return {
        "status": "intent_detected",
        "intent": intent,
        "options": PRODUCT_OPTIONS if intent == "Product Issues" else [],
        "confidence": confidence,
        "response": response
    }


# -----------------------------------------
# HANDLE CLARIFICATION REPLIES
# -----------------------------------------

def handle_clarification_reply(
    session_id,
    user_message
):

    conversation = get_clarification_data(session_id)

    if not conversation:
        return {
            "status": "error",
            "response": "Please describe your issue again."
        }

    updated_conversation = add_clarification_answer(
        session_id,
        user_message
    )

    if not updated_conversation:
        return {
            "status": "error",
            "response": "Please start a new conversation."
        }

    add_llm_message(session_id, "user", user_message)

    # Understand the latest customer answer using Gemini.
    understanding = get_understood_message(
        user_message,
        {
            "original_message": updated_conversation["original_message"],
            "conversation_history": updated_conversation["history"],
            "previous_answers": updated_conversation["answers"]
        }
    )

    understood_answer = understanding.get(
        "meaning",
        user_message
    )

    # Combine original complaint and understood answers.
    combined_message = (
        updated_conversation["original_message"]
        + " "
        + " ".join(
            updated_conversation["answers"][:-1]
        )
        + " "
        + understood_answer
    )

    print("Original message:",
          updated_conversation["original_message"])

    print("Understood answer:", understood_answer)

    print("Combined message:", combined_message)

    # ML classification after clarification.
    result = detect_intent(combined_message)

    print("Updated ML prediction:", result)

    confidence = result["confidence"]

    # Check whether intent is now identified.
    if (
        not result.get("needs_clarification", False)
        and confidence >= 0.60
    ):

        response = generate_response(
            result["intent"],
            session_id,
            updated_conversation["original_message"]
        )

        return {
            "status": "intent_detected",
            "intent": result["intent"],
            "options": PRODUCT_OPTIONS if result["intent"] == "Product Issues" else [],
            "confidence": confidence,
            "response": response
        }

    # Maximum two clarification attempts.
    if updated_conversation["clarification_count"] >= 2:

        start_category_selection(session_id)

        return {
            "status": "category_selection_required",
            "response": (
                "I'm still unable to clearly identify your issue. "
                "Please select the category that best describes "
                "your problem."
            ),
            "options": INTENT_CATEGORIES
        }

    # Ask the second clarification question.
    clarification = get_intent_clarification(
        combined_message,
        result.get("possible_intent"),
        updated_conversation
    )

    add_llm_message(session_id, "assistant", clarification["question"])

    return {
        "status": "clarification_required",
        "response": clarification["question"],
        "options": clarification["options"],
        "confidence": confidence
    }

# -----------------------------------------
# HANDLE CATEGORY SELECTION
# -----------------------------------------

def handle_category_selection(
    session_id,
    user_message
):

    selected_intent = user_message.strip()

    if selected_intent not in INTENT_CATEGORIES:

        return {
            "status": "category_selection_required",
            "response": (
                "Please select one of the available categories."
            ),
            "options": INTENT_CATEGORIES
        }

    conversation = get_clarification_data(session_id) or {}
    original_message = conversation.get("original_message", user_message)

    add_llm_message(session_id, "user", user_message)

    response = generate_response(
        selected_intent,
        session_id,
        original_message
    )

    return {
        "status": "intent_detected",
        "intent": selected_intent,
        "options": PRODUCT_OPTIONS if selected_intent == "Product Issues" else [],
        "response": response,
        "source": "manual_selection"
    }


# -----------------------------------------
# HANDLE CANCELLATION ORDER ID
# -----------------------------------------

def handle_cancellation_order_id(
    session_id: str,
    user_message: str
):

    order_id = extract_order_id(user_message)

    if not order_id:

        if not is_cancellation_request(user_message):

            switched = leave_order_step(session_id, user_message)

            if switched:
                return switched

        return {
            "status": "cancellation_order_id_required",
            "response": "Please enter a valid numeric order ID."
        }

    result = check_cancellation_eligibility(order_id)

    if not result["success"]:

        return {
            "status": "cancellation_not_eligible",
            "response": result["message"]
        }

    order = result["order"]

    start_cancellation_confirmation(
        session_id,
        order_id,
        order
    )

    return {
        "status": "cancellation_confirmation_required",
        "order_id": order_id,
        "response": (
            f"Your order #{order_id} is eligible for cancellation. "
            "Are you sure you want to cancel this order? "
            "Please reply Yes or No."
        )
    }


# -----------------------------------------
# HANDLE CANCELLATION CONFIRMATION
# -----------------------------------------

def handle_cancellation_confirmation(
    session_id: str,
    user_message: str
):

    cancellation = get_cancellation_data(session_id)

    if not cancellation or not cancellation.get("order_id"):

        return {
            "status": "error",
            "response": (
                "Cancellation session not found. Please start again."
            )
        }

    answer = user_message.strip().lower().rstrip(".!")

    if answer in [
        "yes",
        "yes please",
        "confirm",
        "y"
    ]:

        order_id = cancellation["order_id"]

        result = cancel_order(order_id)

        if result["success"]:

            clear_conversation(session_id)

            return {
                "status": "cancellation_success",
                "order_id": order_id,
                "response": result["message"]
            }

        return {
            "status": "cancellation_failed",
            "order_id": order_id,
            "response": result["message"]
        }

    if answer in [
        "no",
        "no thanks",
        "don't cancel",
        "do not cancel",
        "n"
    ]:

        clear_conversation(session_id)

        return {
            "status": "cancellation_rejected",
            "order_id": cancellation["order_id"],
            "response": (
                "Your cancellation request has been stopped. "
                "Your order remains unchanged."
            )
        }

    return {
        "status": "waiting_for_cancellation_confirmation",
        "response": (
            "Please reply Yes to cancel your order or No to keep it."
        )
    }
