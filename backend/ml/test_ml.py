
from backend.ml.ml_service import predict_intent

test_messages = [
    "I want my money back",
    "Where is my refund?",
    "My payment has not been returned",
    "I haven't received my money",
    "Can you check when I will get my refund?",
    "The amount is not credited to my bank account",
    "Please return my money",
    "My refund is delayed"
]

for message in test_messages:
    print("Message:", message)
    print("Predicted Intent:", predict_intent(message))
    print("-" * 50)
