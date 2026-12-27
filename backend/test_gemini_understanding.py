from chatbotf1.llm_service import analyze_customer_message

messages = [
    "dont remembr my orderid",
    "i wnt to chek my refnd",
    "my prodct is damagd",
    "paymnt dedctd twic",
    "ok"
]

for message in messages:
    print("\nCustomer:", message)

    result = analyze_customer_message(message)

    print("Gemini:", result)