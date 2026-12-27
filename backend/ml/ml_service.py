# Uses the same model and text cleaning as the chatbot.
from chatbotf1.intent_service import classify_complaint


def predict_intent(complaint: str):

    if not complaint or not complaint.strip():
        raise ValueError("Complaint cannot be empty")

    text = complaint.lower()

    # Delivery-related keyword checks
    delivery_keywords = [
        "not arrived",
        "not delivered",
        "hasn't arrived",
        "has not arrived",
        "package is late",
        "delivery is late",
        "where is my order",
        "where is my package",
        "package missing",
        "order delayed"
    ]

    # "My refund has not arrived" is not a delivery problem.
    if any(word in text for word in ["refund", "money", "payment"]):
        delivery_keywords = []

    for keyword in delivery_keywords:
        if keyword in text:
            return "Delivery Issues"

    # Use ML model for other complaints
    return classify_complaint(complaint)["predicted_intent"]
