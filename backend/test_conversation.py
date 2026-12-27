from chatbotf1.conversation_service import (
    start_llm_conversation,
    add_llm_message,
    get_llm_conversation,
    update_collected_info
)

session_id = "test_session_101"

# Start a new conversation
start_llm_conversation(
    session_id,
    "Return Requests",
    "My laptop is damaged and I want to return it."
)

# Save chatbot's question
add_llm_message(
    session_id,
    "assistant",
    "Please provide your order number."
)

# Save customer's answer
add_llm_message(
    session_id,
    "user",
    "My order number is 1052."
)

# Save extracted information
update_collected_info(
    session_id,
    {"order_id": "1052"}
)

# Retrieve conversation
conversation = get_llm_conversation(session_id)

print("Conversation Details:")
print(conversation)


from chatbotf1.conversation_service import set_waiting_for_order

# Change conversation state to waiting for order ID
set_waiting_for_order(session_id, "Return Requests")

# Retrieve updated conversation
conversation = get_llm_conversation(session_id)

print("\nAfter setting order ID state:")
print(conversation)