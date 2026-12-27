from chatbotf1.llm_service import generate_contextual_followup

history = [
    {
        "role": "user",
        "content": "My laptop is damaged and I want to return it."
    },
    {
        "role": "assistant",
        "content": "Please provide your order number."
    },
    {
        "role": "user",
        "content": "My order number is 1052."
    }
]

question = generate_contextual_followup(
    intent="Return Requests",
    conversation_history=history,
    collected_info={"order_id": "1052"}
)

print("Next Follow-up Question:")
print(question)