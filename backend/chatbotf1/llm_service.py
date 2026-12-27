
import os
import json
from dotenv import load_dotenv
from google import genai


# -----------------------------------------
# GEMINI CONFIGURATION
# -----------------------------------------

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env file")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# -----------------------------------------
# RETURNWISE APPLICATION SCOPE
# -----------------------------------------

RETURNWISE_SCOPE = """
ReturnWise AI is an e-commerce customer support application.

Supported functionalities:

1. Product Issues
2. Delivery Issues
3. Refund Issues
4. Return Requests
5. Order Management
6. Payment Issues
7. Account & Security
8. Invoice & Billing
9. Customer Service
10. General / Other

The application supports:
- ML-based complaint classification using TF-IDF
  and Logistic Regression.
- Conversational customer support using Gemini.
- Customer clarification and contextual follow-ups.
- Order lookup.
- Return eligibility checking using database policies.
- Return request creation.
- Refund status tracking.
- Order cancellation with eligibility checks
  and confirmation.
- Existing bank account confirmation workflow.

The application does not support:
- Photo uploads or image-based damage detection.
- Actual money transfers or automatic refund processing.
- UPI ID collection or UPI refund processing.
- Collecting complete bank account numbers or IFSC codes.
- Collecting card numbers, PINs, passwords or OTPs.
- Live shipping or payment gateway integrations.
- Services that are not implemented.
"""


# -----------------------------------------
# CUSTOMER RESPONSE RULES
# -----------------------------------------

CUSTOMER_RESPONSE_RULES = """
Response style:

1. Use simple, natural English.
2. Keep responses to 1-2 short sentences.
3. Prefer 15-25 words and never exceed 30 words
   unless an explanation is necessary.
4. Ask only ONE question at a time.
5. Avoid unnecessary apologies and repeated greetings.
6. Do not repeat information already provided.
7. Focus on the current task.
8. Do not give long explanations unless requested.
9. Never invent order details, refund status or policies.
10. Never claim an operation succeeded without
    backend confirmation.
"""


# -----------------------------------------
# STRICT GEMINI RESTRICTIONS
# -----------------------------------------

GEMINI_RESTRICTIONS = """
STRICT DATABASE AND BACKEND CONTROL:

1. MySQL is the source of application records.
2. FastAPI controls all workflows and business logic.
3. Use only information supplied by the backend.
4. Never invent database fields or customer information.
5. Never assume missing order or payment details.
6. Never independently decide what information is
   required next.
7. Never introduce a new workflow or process.
8. Never independently approve returns, refunds
   or cancellations.
9. Never claim that an operation succeeded without
   backend confirmation.
10. Never invent return policies or eligibility results.
11. Never request unsupported or sensitive information.

"""


QUESTION_CONTROL = """
STRICT QUESTION CONTROL:

1. Ask only for the exact field specified by FastAPI.
2. Do not ask for any additional field.
3. Do not change the requested field.
4. Do not combine multiple questions.
5. Do not repeat a question already answered.
6. Do not create questions based on assumptions.
7. If no required field is supplied, do not generate
   a new question.
8. Gemini only phrases the question.
9. FastAPI decides which field is required.
"""


LANGUAGE_RULES = """
LANGUAGE UNDERSTANDING:

1. Understand spelling and grammar mistakes.
2. Understand informal language and short forms.
3. Understand incomplete sentences using conversation context.
4. Preserve the customer's actual meaning.
5. Never invent information that the customer did not provide.
"""


# -----------------------------------------
# HELPER: GENERATE GEMINI RESPONSE
# -----------------------------------------

def generate_gemini_response(prompt):

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return None

        return response.text.strip()

    except Exception as e:
        print("Gemini error:", e)
        return None


# -----------------------------------------
# HELPER: PARSE JSON RESPONSE
# -----------------------------------------

def parse_json_response(response_text):

    if not response_text:
        return None

    try:
        return json.loads(response_text)

    except json.JSONDecodeError:
        pass

    try:
        cleaned = response_text.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

        return json.loads(cleaned.strip())

    except (json.JSONDecodeError, IndexError):
        print("Gemini returned invalid JSON:", response_text)
        return None


# -----------------------------------------
# GENERATE ONLY BACKEND-REQUESTED QUESTION
# -----------------------------------------

def generate_field_question(
    next_required_field,
    conversation_context=None
):

    if not isinstance(next_required_field, str):
        return None

    next_required_field = next_required_field.strip()

    if not next_required_field:
        return None

    prompt = f"""
    You are a question-wording assistant for ReturnWise AI.

    {RETURNWISE_SCOPE}

    {CUSTOMER_RESPONSE_RULES}

    {GEMINI_RESTRICTIONS}
    {QUESTION_CONTROL}

    The backend has specified exactly one required field.

    REQUIRED FIELD:
    {next_required_field}

    CONVERSATION CONTEXT:
    {conversation_context}

    YOUR TASK:

    Convert the specified required field into one short,
    natural customer-facing question.

    STRICT RULES:

    1. Ask only for the REQUIRED FIELD.
    2. Do not introduce any other field.
    3. Do not introduce another workflow.
    4. Do not assume additional requirements.
    5. Do not ask for information already provided.
    6. Do not add a second question.
    7. Do not perform any operation.
    8. Return only the question.

    FastAPI decides what information is required.
    You only phrase the question.

    """

    return generate_gemini_response(prompt)


# -----------------------------------------
# UNDERSTAND CUSTOMER MESSAGE
# -----------------------------------------

def understand_customer_message(user_message):

    prompt = f"""
    You are a customer message understanding assistant
    for ReturnWise AI.

    {RETURNWISE_SCOPE}

    {CUSTOMER_RESPONSE_RULES}

    {GEMINI_RESTRICTIONS}

    Understand the customer's message, even when it contains:

    - Spelling mistakes.
    - Grammar mistakes.
    - Short forms.
    - Informal language.
    - Incomplete sentences.
    - Missing punctuation.
    - Incorrectly typed words.

    RULES:

    1. Correct spelling and grammar mentally.
    2. Preserve the customer's actual meaning.
    3. Do not invent information.
    4. Preserve order IDs, dates and other important details.
    5. Do not assign a final complaint category.
    6. Do not make business decisions.
    7. Do not assume missing information.

    Customer message:
    {user_message}

    Return only:
    1. A corrected version of the customer's message.
    2. The meaning of the message in simple English.
    """

    return generate_gemini_response(prompt)


# -----------------------------------------
# STRUCTURED CUSTOMER MESSAGE UNDERSTANDING
# -----------------------------------------

def analyze_customer_message(user_message, current_context=None):

    prompt = f"""
    You are a language understanding assistant
    for ReturnWise AI.

    {RETURNWISE_SCOPE}

    {GEMINI_RESTRICTIONS}

    {LANGUAGE_RULES}

    Never change order IDs, email addresses, digits or yes/no answers.
    Read a short reply such as "yes" against the previous question.

    CURRENT CONVERSATION CONTEXT:
    {current_context}

    Understand the customer's message using BOTH:
    1. The customer's current message.
    2. The current conversation context.

    The customer may use spelling mistakes, informal language,
    abbreviations or incomplete sentences.

    IMPORTANT CONTEXT RULES:

    If the customer says:
    - "dont know"
    - "don't know"
    - "not sure"
    - "can't remember"
    - "can't find it"
    - "I don't have it"

    Interpret what information they cannot provide
    using the CURRENT CONVERSATION CONTEXT.

    Examples:

    If waiting_for is "order_id":
    "dont know" means the customer does not know their order ID.
    Set is_recovery_request to true.
    Set recovery_context to "order_id".

    If waiting_for is "purchase_date":
    "dont know" means the customer does not know their purchase date.
    Set recovery_context to "purchase_date".

    If waiting_for is "invoice":
    "cant find it" means the customer cannot find their invoice.
    Set recovery_context to "invoice".

    If waiting_for is "payment_id":
    "dont remember" means the customer cannot remember their payment ID.
    Set recovery_context to "payment_id".

    Do not classify ordinary acknowledgements such as
    "ok", "yes" or "thanks" as recovery requests.

    Customer message:
    {user_message}

    Return valid JSON only, using exactly these fields:

    {{
        "corrected_message": "Corrected customer message",
        "meaning": "Meaning in simple English",
        "is_recovery_request": false,
        "recovery_context": null
    }}

    RULES:

    1. Preserve the actual customer meaning.
    2. Do not invent information.
    3. Do not assign a final complaint category.
    4. Do not make business decisions.
    5. Set is_recovery_request to true only when the customer
       cannot remember, find or provide required information.
    6. recovery_context must be one of:
       "order_id", "purchase_date", "invoice", "payment_id", or null.
    7. If there is insufficient context, use false and null.
    8. Return JSON only. No Markdown or explanations.
    """

    response_text = generate_gemini_response(prompt)

    result = parse_json_response(response_text)

    if not isinstance(result, dict):
        return None

    if not isinstance(result.get("corrected_message"), str):
        return None

    if not isinstance(result.get("meaning"), str):
        return None

    if not isinstance(result.get("is_recovery_request"), bool):
        return None

    allowed_contexts = {
        "order_id",
        "purchase_date",
        "invoice",
        "payment_id",
        None
    }

    if result.get("recovery_context") not in allowed_contexts:
        return None

    if (
        result["is_recovery_request"]
        and result["recovery_context"] is None
    ):
        return None

    return result


# -----------------------------------------
# GENERATE FOLLOW-UP QUESTION
# -----------------------------------------

def generate_followup_question(
    intent,
    customer_message,
    collected_info=None,
    next_required_field=None
):

    if collected_info is None:
        collected_info = {}

    # Gemini cannot decide the next required field.
    if not next_required_field:
        return None

    context = {
        "intent": intent,
        "customer_message": customer_message,
        "collected_info": collected_info
    }

    return generate_field_question(
        next_required_field,
        context
    )


# -----------------------------------------
# EXTRACT CUSTOMER INFORMATION
# -----------------------------------------

def extract_customer_information(
    customer_message,
    required_fields
):

    prompt = f"""
    You are an information extraction assistant
    for ReturnWise AI.

    {RETURNWISE_SCOPE}

    {GEMINI_RESTRICTIONS}

    Extract requested information from the customer's message.

    Customer message:
    {customer_message}

    Required fields:
    {required_fields}

    RULES:

    1. Extract only explicitly provided information.
    2. Do not guess or invent values.
    3. If a field is missing, return null.
    4. Return valid JSON only.
    5. Use the required field names as JSON keys.
    6. Do not extract passwords, PINs, OTPs,
       complete bank details, UPI IDs or card details.
    7. Do not treat customer statements as database verification.
    8. Do not make business decisions.
    9. Do not add fields that were not requested.

    Return JSON only.
    """

    response_text = generate_gemini_response(prompt)

    result = parse_json_response(response_text)

    if not isinstance(result, dict):
        return None

    return result


# -----------------------------------------
# GENERATE CONTEXTUAL FOLLOW-UP
# -----------------------------------------

def generate_contextual_followup(
    intent,
    conversation_history,
    collected_info=None,
    next_required_field=None
):

    if collected_info is None:
        collected_info = {}

    # No field supplied by backend = no new question.
    if not next_required_field:
        return None

    conversation_text = ""

    for message in conversation_history:
        conversation_text += (
            f"{message['role']}: {message['content']}\n"
        )

    context = {
        "intent": intent,
        "conversation": conversation_text,
        "collected_info": collected_info
    }

    return generate_field_question(
        next_required_field,
        context
    )


# -----------------------------------------
# GENERATE ONE CLARIFICATION QUESTION
# -----------------------------------------

def generate_clarification_question(conversation_history):

    conversation_text = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in conversation_history
    )

    prompt = f"""
    You are the customer support assistant for ReturnWise AI.

    {RETURNWISE_SCOPE}

    {CUSTOMER_RESPONSE_RULES}

    CONVERSATION SO FAR:
    {conversation_text}

    The complaint is still unclear. Ask ONE short question that helps
    identify what the customer needs help with.

    Do not repeat an earlier question. Do not ask for order IDs, email,
    bank or payment details. Return only the question.
    """

    return generate_gemini_response(prompt)


# -----------------------------------------
# GENERATE NATURAL CONVERSATIONAL RESPONSE
# -----------------------------------------
def generate_conversational_response(
    intent,
    conversation_history,
    customer_message,
    understood_message,
    collected_info=None
):

    if collected_info is None:
        collected_info = {}

    conversation_text = ""

    for message in conversation_history:
        conversation_text += (
            f"{message['role']}: {message['content']}\n"
        )

    prompt = f"""
    You are the conversational customer support assistant
    for ReturnWise AI.

    APPLICATION SCOPE:
    {RETURNWISE_SCOPE}

    RESPONSE STYLE:
    {CUSTOMER_RESPONSE_RULES}

    BACKEND RESTRICTIONS:
    {GEMINI_RESTRICTIONS}

    CURRENT INTENT:
    {intent}

    CONVERSATION HISTORY:
    {conversation_text}

    LATEST CUSTOMER MESSAGE:
    {customer_message}

    UNDERSTOOD MEANING:
    {understood_message}

    INFORMATION ALREADY COLLECTED:
    {collected_info}

    YOUR TASK:
    Continue the conversation naturally and understand
    the customer's problem before any backend workflow begins.

    IMPORTANT CONVERSATION RULES:

    1. First acknowledge the customer's problem.
    2. For Product Issues, ask about the actual product
       problem, such as damage, defect, missing parts,
       or malfunction.
    3. Do not ask for an order ID during this
       problem-understanding conversation.
    4. Never independently request order IDs, email,
       phone numbers or other structured workflow fields.
    5. Only ask one relevant question at a time.
    6. Do not repeat questions already answered.
    7. Do not automatically convert Product Issues into
       Return Requests.
    8. Do not independently start return, refund,
       cancellation or replacement workflows.
    9. Do not promise a resolution.
    10. Do not invent order details, policies or database data.
    11. Do not change the ML-classified intent.
    12. Use simple, polite customer-friendly language.
    13. Return only the customer-facing response.

    """

    return generate_gemini_response(prompt)
