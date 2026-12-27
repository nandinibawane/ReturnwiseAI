import joblib
import re
import string
from pathlib import Path

# Load trained model
MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "returnwise_intent_model.pkl"
model = joblib.load(MODEL_PATH)


# Clean user complaint
def clean_text(text):
    text = str(text).lower()

    text = re.sub(r"http\S+|www\S+", "", text)

    text = text.translate(
        str.maketrans("", "", string.punctuation)
    )

    text = re.sub(r"\s+", " ", text).strip()

    return text


# Predict complaint category
def classify_complaint(text):

    cleaned_text = clean_text(text)

    probabilities = model.predict_proba([cleaned_text])[0]

    top_indices = probabilities.argsort()[-2:][::-1]

    return {
        "predicted_intent": model.classes_[top_indices[0]],
        "confidence": float(probabilities[top_indices[0]]),
        "second_intent": model.classes_[top_indices[1]],
        "second_confidence": float(probabilities[top_indices[1]])
    }

def check_confidence(result, threshold=0.60):

    if result["confidence"] >= threshold:
        return {
            "status": "confident",
            "intent": result["predicted_intent"],
            "confidence": result["confidence"]
        }

    return {
        "status": "uncertain",
        "intent": None,
        "confidence": result["confidence"],
        "possible_intent": result["predicted_intent"]
    }


def detect_intent(user_message):

    result = classify_complaint(user_message)

    confidence_result = check_confidence(result)

    # Vague messages always require clarification
    if is_vague_message(user_message):
        return {
            "needs_clarification": True,
            "intent": None,
            "possible_intent": result["predicted_intent"],
            "confidence": result["confidence"],
            "response": (
                "Sure! I'll help you. "
                "Could you briefly describe what went wrong "
                "with your order, product, payment, or account?"
            )
        }

    if confidence_result["status"] == "confident":
        return {
            "needs_clarification": False,
            "intent": confidence_result["intent"],
            "confidence": confidence_result["confidence"],
            "response": None
        }

    return {
        "needs_clarification": True,
        "intent": None,
        "possible_intent": confidence_result["possible_intent"],
        "confidence": confidence_result["confidence"],
        "response": (
            "I want to understand your issue better. "
            "Could you please provide a few more details?"
        )
    }


def is_vague_message(text):

    vague_phrases = [
        "help me",
        "help me with something",
        "i need help",
        "i have a problem",
        "there is an issue",
        "something is wrong",
        "can you help me",
        "i need assistance"
    ]

    # Ignore punctuation so "Help me!" also counts as vague.
    message = clean_text(text)

    return message in vague_phrases