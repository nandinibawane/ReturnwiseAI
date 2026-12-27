conversations = {}


# -----------------------------------------
# ORDER ID COLLECTION
# -----------------------------------------
def set_waiting_for_order(
    session_id: str,
    intent: str,
    requested_action=None,
    requested_resolution=None
):
    if session_id not in conversations:
        conversations[session_id] = {}

    conversation = conversations[session_id]

    conversation["intent"] = intent

    if requested_action:
        conversation["requested_action"] = requested_action

    if requested_resolution:
        conversation["requested_resolution"] = requested_resolution

    conversation["waiting_for"] = "order_id"

def get_waiting_intent(session_id: str):

    conversation = conversations.get(session_id)

    if conversation:
        return conversation.get("intent")

    return None


def get_waiting_for(session_id: str):

    conversation = conversations.get(session_id)

    if conversation:
        return conversation.get("waiting_for")

    return None


def clear_conversation(session_id: str):

    conversations.pop(session_id, None)


def update_waiting_for(session_id: str, waiting_for: str):

    if session_id in conversations:
        conversations[session_id]["waiting_for"] = waiting_for


# -----------------------------------------
# INTENT CLARIFICATION
# -----------------------------------------

def start_clarification(session_id: str, user_message: str):

    history = conversations.get(session_id, {}).get("history", [])

    conversations[session_id] = {
        "history": history + [{"role": "user", "content": user_message}],
        "original_message": user_message,
        "answers": [],
        "clarification_count": 0,
        "waiting_for": "clarification",
        "awaiting_category_selection": False
    }


def add_clarification_answer(session_id: str, answer: str):

    if session_id not in conversations:
        return None

    conversations[session_id]["answers"].append(answer)
    conversations[session_id]["clarification_count"] += 1

    return conversations[session_id]


def get_clarification_data(session_id: str):

    return conversations.get(session_id)


def start_category_selection(session_id: str):

    if session_id in conversations:
        conversations[session_id]["waiting_for"] = "category_selection"
        conversations[session_id]["awaiting_category_selection"] = True


# -----------------------------------------
# GEMINI CONVERSATION
# -----------------------------------------

def start_llm_conversation(
    session_id: str,
    intent: str,
    user_message: str
):
    previous = conversations.get(session_id, {})

    history = previous.get("history") or [
        {"role": "user", "content": user_message}
    ]

    conversations[session_id] = {
        "intent": intent,
        "original_intent": intent,
        "original_message": previous.get(
            "original_message", user_message
        ),
        "history": history,
        "collected_info": {},
        "followup_count": 0,
        "requested_action": None,
        "requested_resolution": None,
        "waiting_for": "llm_followup"
    }

def update_llm_intent(session_id: str, new_intent: str):

    if session_id not in conversations:
        return False

    conversations[session_id]["intent"] = new_intent

    return True

def update_requested_action(
    session_id: str,
    action: str,
    resolution: str = None
):
    if session_id not in conversations:
        return False

    conversations[session_id]["requested_action"] = action

    if resolution:
        conversations[session_id]["requested_resolution"] = resolution

    return True
def add_llm_message(session_id: str, role: str, content: str):

    if session_id not in conversations:
        return None

    if "history" not in conversations[session_id]:
        conversations[session_id]["history"] = []

    conversations[session_id]["history"].append({
        "role": role,
        "content": content
    })

    return conversations[session_id]


def get_llm_conversation(session_id: str):

    return conversations.get(session_id)


def update_collected_info(session_id: str, information: dict):

    if session_id not in conversations:
        return None

    if "collected_info" not in conversations[session_id]:
        conversations[session_id]["collected_info"] = {}

    conversations[session_id]["collected_info"].update(information)

    return conversations[session_id]


# -----------------------------------------
# BANK ACCOUNT CONFIRMATION
# -----------------------------------------

def start_bank_confirmation(
    session_id: str,
    order_id: int,
    customer_id: int
):

    if session_id not in conversations:
        conversations[session_id] = {}

    conversations[session_id]["waiting_for"] = "bank_digits"
    conversations[session_id]["order_id"] = order_id
    conversations[session_id]["customer_id"] = customer_id
    conversations[session_id]["bank_digits_matched"] = False
    # Keep the failed count if the flow restarts in the same session.
    conversations[session_id].setdefault("bank_attempts", 0)


def get_bank_confirmation_data(session_id: str):

    conversation = conversations.get(session_id)

    if conversation:
        return {
            "customer_id": conversation.get("customer_id"),
            "order_id": conversation.get("order_id"),
            "bank_digits_matched": conversation.get(
                "bank_digits_matched", False
            )
        }

    return None


def record_bank_attempt(session_id: str):

    conversation = conversations.get(session_id)

    if conversation is None:
        return 0

    conversation["bank_attempts"] = conversation.get("bank_attempts", 0) + 1

    return conversation["bank_attempts"]


def mark_bank_digits_matched(session_id: str):

    if session_id in conversations:
        conversations[session_id]["bank_digits_matched"] = True
        conversations[session_id]["waiting_for"] = "bank_confirmation"


# -----------------------------------------
# ORDER CANCELLATION
# -----------------------------------------

def start_order_cancellation(
    session_id: str,
    user_message: str
):

    # Keep the history from earlier in this conversation.
    previous = conversations.get(session_id, {})

    conversations[session_id] = {
        "history": previous.get("history", [])
        + [{"role": "user", "content": user_message}],
        "intent": "Order Management",
        "original_message": user_message,
        "waiting_for": "cancellation_order_id",
        "cancellation_order_id": None,
        "cancellation_order_details": None
    }


def start_cancellation_confirmation(
    session_id: str,
    order_id: int,
    order_details: dict
):

    if session_id not in conversations:
        conversations[session_id] = {}

    conversations[session_id]["intent"] = "Order Management"
    conversations[session_id]["waiting_for"] = "cancellation_confirmation"
    conversations[session_id]["cancellation_order_id"] = order_id
    conversations[session_id]["cancellation_order_details"] = order_details


def get_cancellation_data(session_id: str):

    conversation = conversations.get(session_id)

    if not conversation:
        return None

    return {
        "order_id": conversation.get("cancellation_order_id"),
        "order_details": conversation.get("cancellation_order_details")
    }


# -----------------------------------------
# EMAIL-BASED ORDER SELECTION
# -----------------------------------------

def start_order_selection(session_id: str, orders: list):

    if session_id not in conversations:
        conversations[session_id] = {}

    # Preserve existing intent and Gemini conversation data.
    conversations[session_id]["waiting_for"] = "order_selection"

    conversations[session_id]["matched_order_ids"] = [
        int(order["order_id"]) for order in orders
    ]

    conversations[session_id]["matched_orders"] = orders

    # Clear any previous selection.
    conversations[session_id].pop("selected_order_id", None)


def get_order_selection_data(session_id: str):

    conversation = conversations.get(session_id)

    if not conversation:
        return None

    return {
        "matched_order_ids": conversation.get("matched_order_ids", []),
        "matched_orders": conversation.get("matched_orders", [])
    }


def validate_selected_order(session_id: str, order_id: int):

    conversation = conversations.get(session_id)

    if not conversation:
        return False

    matched_order_ids = conversation.get("matched_order_ids", [])

    try:
        selected_order_id = int(order_id)
    except (TypeError, ValueError):
        return False

    if selected_order_id in matched_order_ids:

        conversation["selected_order_id"] = selected_order_id
        conversation["waiting_for"] = "order_id"

        return True

    return False


# -----------------------------------------
# RETURN REQUEST WORKFLOW
# -----------------------------------------

def start_return_reason(
    session_id: str,
    order_id: int,
    eligibility: dict
):

    if session_id not in conversations:
        conversations[session_id] = {}

    conversations[session_id]["intent"] = "Return Requests"
    conversations[session_id]["waiting_for"] = "return_reason"

    conversations[session_id]["return_order_id"] = order_id
    conversations[session_id]["return_eligibility"] = eligibility

    conversations[session_id]["return_reason"] = None
    conversations[session_id]["return_request_id"] = None


def start_return_confirmation(
    session_id: str,
    order_id: int,
    return_reason: str,
    eligibility: dict
):

    if session_id not in conversations:
        conversations[session_id] = {}

    conversations[session_id]["intent"] = "Return Requests"
    conversations[session_id]["waiting_for"] = "return_confirmation"

    conversations[session_id]["return_order_id"] = order_id
    conversations[session_id]["return_reason"] = return_reason
    conversations[session_id]["return_eligibility"] = eligibility


def get_return_data(session_id: str):

    conversation = conversations.get(session_id)

    if not conversation:
        return None

    return {
        "order_id": conversation.get("return_order_id"),
        "return_reason": conversation.get("return_reason"),
        "eligibility": conversation.get("return_eligibility"),
        "request_id": conversation.get("return_request_id")
    }


def mark_return_request_created(
    session_id: str,
    request_id: int
):

    if session_id not in conversations:
        return False

    conversations[session_id]["return_request_id"] = request_id
    conversations[session_id]["waiting_for"] = None

    return True
