from chatbotf1.conversation_service import (
    start_clarification,
    add_clarification_answer,
    start_category_selection,
    get_waiting_for
)

from chatbotf1.chatbot_service import handle_category_selection

session_id = "test_session"

start_clarification(session_id, "I have a problem with my order")

add_clarification_answer(session_id, "It is related to something I purchased")
add_clarification_answer(session_id, "I am still not sure how to describe it")

start_category_selection(session_id)

print(get_waiting_for(session_id))

# result = handle_category_selection(session_id, "Refund Issues")
# print(result)

result = handle_category_selection("test_session_2", "Something else")
print(result)