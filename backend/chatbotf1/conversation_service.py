
conversations = {}

def set_waiting_for_order(session_id: str, intent: str):
    conversations[session_id] = intent

def get_waiting_intent(session_id: str):
    return conversations.get(session_id)

def clear_conversation(session_id: str):
    conversations.pop(session_id, None)
