#created a separate file direct model predict new complaint and givr
import joblib
import re
import string
from pathlib import Path

# Get model path
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "complaint_model.joblib"

# Load the trained ML model
model = joblib.load(MODEL_PATH)


# Clean customer complaint
def clean_text(text):

    text = text.lower()

    text = re.sub(r"http\S+|www\S+", "", text)

    text = text.translate(
        str.maketrans("", "", string.punctuation)
    )

    text = re.sub(r"\s+", " ", text).strip()

    return text


# Predict customer complaint intent
def predict_complaint_intent(utterance):

    cleaned_text = clean_text(utterance)

    prediction = model.predict([cleaned_text])[0]

    return prediction