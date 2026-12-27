import os
from dotenv import load_dotenv
from google import genai

print("Step 1: Starting test...")

load_dotenv()
print("Step 2: Environment file loaded.")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: API key not found.")
    exit()

print("Step 3: API key found.")

client = genai.Client(api_key=api_key)
print("Step 4: Gemini client created.")

print("Step 5: Sending request to Gemini...")

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="A customer says: my laptop is damaged and I want to return it. Explain the issue."
)

print("Step 6: Response received.")
print(response.text)