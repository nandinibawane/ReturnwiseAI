import joblib
from pathlib import Path

# Get the main ReturnwiseAI project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Locate the model inside the models folder
MODEL_PATH = BASE_DIR / "models" / "complaint_classifier.pkl"

model = joblib.load(MODEL_PATH)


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

    for keyword in delivery_keywords:
        if keyword in text:
            return "Delivery Issues"

    # Use ML model for other complaints
    prediction = model.predict([complaint])

    return prediction[0]