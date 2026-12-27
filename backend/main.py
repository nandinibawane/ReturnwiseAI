
import mysql.connector

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

from ml.ml_service import predict_intent
from orders.order_service import get_order_details

from chatbotf1.chatbot_service import (
    start_chatbot,
    handle_customer_reply,
    handle_cancellation_order_id,
    handle_cancellation_confirmation,
    extract_order_id,
    is_stop_request,
    is_cancellation_request,
    ORDER_REQUIRED_INTENTS
)

from chatbotf1.conversation_service import (
    get_waiting_intent,
    get_waiting_for,
    update_waiting_for,
    get_llm_conversation,
    add_llm_message,
    update_collected_info,
    get_bank_confirmation_data,
    start_return_confirmation,
    get_return_data,
    mark_return_request_created
)

from chatbotf1.support_service import create_support_ticket

from returns.return_service import check_return_eligibility
from returns.return_request_service import create_return_request

from refunds.refund_service import get_refund_details


# -----------------------------------------
# FASTAPI APPLICATION
# -----------------------------------------

app = FastAPI(
    title="ReturnWise AI API",
    description="AI-powered e-commerce complaint classification",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------------------
# DATABASE ERRORS
# -----------------------------------------

@app.exception_handler(mysql.connector.Error)
def database_error(request, error):

    print("Database error:", error)

    return JSONResponse(
        status_code=503,
        content={
            "detail": "The database is unavailable. Please try again later."
        }
    )


# -----------------------------------------
# REQUEST MODELS
# -----------------------------------------

class ComplaintRequest(BaseModel):

    complaint: str = Field(min_length=1)

    model_config = {
        "str_strip_whitespace": True
    }


class ChatRequest(BaseModel):

    complaint: str = Field(min_length=1)
    session_id: str = Field(min_length=1)

    model_config = {
        "str_strip_whitespace": True
    }


class ReturnRequest(BaseModel):

    order_id: int
    return_reason: str = Field(min_length=1, max_length=255)

    model_config = {
        "str_strip_whitespace": True
    }


# -----------------------------------------
# HOME
# -----------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to ReturnWise AI API",
        "status": "Running"
    }


# -----------------------------------------
# ML PREDICTION
# -----------------------------------------

@app.post("/predict")
def predict_complaint(request: ComplaintRequest):

    try:

        intent = predict_intent(request.complaint)

        return {
            "complaint": request.complaint,
            "predicted_intent": intent
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# -----------------------------------------
# GET ORDER DETAILS
# -----------------------------------------

@app.get("/orders/{order_id}")
def read_order(order_id: int):

    order = get_order_details(order_id)

    if order is None:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# -----------------------------------------
# CHAT ENDPOINT
# -----------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):

    session_id = request.session_id
    complaint = request.complaint

    waiting_for = get_waiting_for(session_id)
    waiting_intent = get_waiting_intent(session_id)

    print("SESSION ID:", session_id)
    print("WAITING FOR:", waiting_for)
    print("WAITING INTENT:", waiting_intent)

    # -----------------------------------------
    # 1. HANDLE BANK LAST FOUR DIGITS
    # -----------------------------------------

    if waiting_for == "bank_digits":

        return handle_customer_reply(
            session_id,
            complaint
        )

    # -----------------------------------------
    # 2. HANDLE BANK YES/NO CONFIRMATION
    # -----------------------------------------

    if waiting_for == "bank_confirmation":

        confirmation = get_bank_confirmation_data(session_id)

        if not confirmation:

            return {
                "status": "error",
                "response": "Bank confirmation session not found."
            }

        result = handle_customer_reply(
            session_id,
            complaint
        )

        if result.get("status") == "success":

            order_id = confirmation["order_id"]

            refund = get_refund_details(order_id)

            if refund is None:

                return {
                    "status": "not_found",
                    "response": (
                        "Your bank account confirmation was recorded, "
                        "but refund details could not be found."
                    )
                }

            response = (
                "Your bank account confirmation was recorded successfully.\n\n"
                "Here are your refund details:\n"
                f"Refund ID: {refund['refund_id']}\n"
                f"Order ID: {refund['order_id']}\n"
                f"Refund Amount: ₹{refund['refund_amount']:,.2f}\n"
                f"Refund Status: {refund['refund_status']}\n"
                f"Refund Date: "
                f"{refund['refund_date'] or 'Not available'}"
            )

            conversation = get_llm_conversation(session_id)

            if conversation:

                add_llm_message(
                    session_id,
                    "assistant",
                    response
                )

            return {
                "status": "success",
                "intent": "Refund Issues",
                "response": response
            }

        return result

    # -----------------------------------------
    # 3. HANDLE CANCELLATION ORDER ID
    # -----------------------------------------

    if waiting_for == "cancellation_order_id":

        return handle_cancellation_order_id(
            session_id,
            complaint
        )

    # -----------------------------------------
    # 4. HANDLE CANCELLATION CONFIRMATION
    # -----------------------------------------

    if waiting_for == "cancellation_confirmation":

        return handle_cancellation_confirmation(
            session_id,
            complaint
        )

    # -----------------------------------------
    # 5. HANDLE RETURN CONFIRMATION
    # -----------------------------------------

    if waiting_for == "return_confirmation":

        return_data = get_return_data(session_id)

        if not return_data:

            return {
                "status": "error",
                "response": (
                    "Return session not found. "
                    "Please start the return process again."
                )
            }

        answer = complaint.strip().lower().rstrip(".!")

        yes_responses = {
            "yes",
            "yes please",
            "confirm",
            "confirmed",
            "proceed",
            "go ahead",
            "sure",
            "ok",
            "okay"
        }

        no_responses = {
            "no",
            "no thanks",
            "cancel",
            "don't proceed",
            "do not proceed"
        }

        # Customer declines submission
        if answer in no_responses:

            update_waiting_for(
                session_id,
                "llm_followup"
            )

            response = (
                "No problem. Your return request has not been submitted."
            )

            conversation = get_llm_conversation(session_id)

            if conversation:

                add_llm_message(
                    session_id,
                    "user",
                    complaint
                )

                add_llm_message(
                    session_id,
                    "assistant",
                    response
                )

            return {
                "status": "cancelled",
                "intent": "Return Requests",
                "response": response
            }

        # Customer confirms submission
        if answer in yes_responses:

            order_id = return_data["order_id"]
            return_reason = return_data["return_reason"]

            if not order_id or not return_reason:

                return {
                    "status": "error",
                    "response": (
                        "Return information is incomplete. "
                        "Please start the return process again."
                    )
                }

            # Insert return request into MySQL
            result = create_return_request(
                order_id,
                return_reason
            )

            if not result["success"]:

                response = result["message"]

                update_waiting_for(
                    session_id,
                    "llm_followup"
                )

                conversation = get_llm_conversation(session_id)

                if conversation:

                    add_llm_message(
                        session_id,
                        "assistant",
                        response
                    )

                return {
                    "status": "error",
                    "intent": "Return Requests",
                    "response": response,
                    "return_request": result
                }

            # Save actual request ID
            mark_return_request_created(
                session_id,
                result["request_id"]
            )

            response = (
                "Your return request has been submitted successfully!\n"
                f"Request ID: {result['request_id']}\n"
                f"Order ID: {order_id}\n"
                f"Return Reason: {return_reason}\n"
                f"Request Status: {result['request_status']}"
            )

            conversation = get_llm_conversation(session_id)

            if conversation:

                add_llm_message(
                    session_id,
                    "user",
                    complaint
                )

                add_llm_message(
                    session_id,
                    "assistant",
                    response
                )

            return {
                "status": "success",
                "intent": "Return Requests",
                "response": response,
                "return_request": result
            }

        # Unclear confirmation
        return {
            "status": "awaiting_confirmation",
            "intent": "Return Requests",
            "response": (
                "Please reply Yes to submit your return request "
                "or No to cancel it."
            )
        }

    # -----------------------------------------
    # 6. HANDLE EMAIL-BASED ORDER SELECTION
    # -----------------------------------------

    if waiting_for == "order_selection":

        selection_result = handle_customer_reply(
            session_id,
            complaint
        )

        if selection_result.get("status") != "order_selected":

            return selection_result

        complaint = str(selection_result["order_id"])

        waiting_for = get_waiting_for(session_id)
        waiting_intent = get_waiting_intent(session_id)

        print("SELECTED ORDER:", complaint)
        print("UPDATED WAITING FOR:", waiting_for)
        print("UPDATED INTENT:", waiting_intent)

    # A second order ID typed after a result
    if (
        waiting_for == "llm_followup"
        and waiting_intent in ORDER_REQUIRED_INTENTS
        and extract_order_id(complaint)
    ):

        waiting_for = "order_id"

    # -----------------------------------------
    # 7. HANDLE NORMAL ORDER ID
    # -----------------------------------------

    if waiting_for == "order_id" and waiting_intent:

        order_id = extract_order_id(complaint)

        if not order_id:

            return handle_customer_reply(
                session_id,
                complaint
            )

        # Fetch order details
        order = get_order_details(order_id)

        if order is None:

            return {
                "status": "not_found",
                "response": (
                    "I couldn't find an order with that ID. "
                    "Please check and try again."
                )
            }

        conversation = get_llm_conversation(session_id)

        # Save order ID
        if conversation:

            add_llm_message(
                session_id,
                "user",
                complaint
            )

            update_collected_info(
                session_id,
                {"order_id": order_id}
            )

        # -----------------------------------------
        # 7.1 REPORT ISSUE
        # -----------------------------------------

        if (conversation or {}).get("requested_action") == "report":

            response = "Please describe the issue briefly."

            if conversation:

                add_llm_message(
                    session_id,
                    "assistant",
                    response
                )

            update_waiting_for(
                session_id,
                "issue_description"
            )

            return {
                "status": "description_required",
                "intent": waiting_intent,
                "order_id": order_id,
                "response": response
            }

        # -----------------------------------------
        # 7.2 REFUND STATUS CHECK
        # -----------------------------------------

        if waiting_intent == "Refund Issues":

            refund = get_refund_details(order_id)

            if refund is None:

                response = (
                    f"No refund record was found for order {order_id}. "
                    "Your refund may not have been initiated yet."
                )

                if conversation:

                    add_llm_message(
                        session_id,
                        "assistant",
                        response
                    )

                update_waiting_for(
                    session_id,
                    "llm_followup"
                )

                return {
                    "status": "not_found",
                    "intent": waiting_intent,
                    "order_id": order_id,
                    "response": response
                }

            refund_status = str(
                refund["refund_status"]
            ).lower()

            response = (
                "Here are your refund details:\n\n"
                f"Refund ID: {refund['refund_id']}\n"
                f"Order ID: {refund['order_id']}\n"
                f"Refund Amount: ₹{refund['refund_amount']:,.2f}\n"
                f"Refund Status: {refund['refund_status']}\n"
                f"Refund Date: "
                f"{refund['refund_date'] or 'Not available'}"
            )

            if refund_status == "pending":

                response += (
                    "\n\nYour refund is currently pending. "
                    "Please check again later for updates."
                )

            elif refund_status in ["completed", "processed"]:

                response += (
                    "\n\nYour refund has been marked as completed."
                )

            elif refund_status == "failed":

                response += (
                    "\n\nYour refund has failed. "
                    "Please contact customer support for assistance."
                )

            else:

                response += (
                    "\n\nPlease contact customer support if you "
                    "need further clarification about this status."
                )

            if conversation:

                add_llm_message(
                    session_id,
                    "assistant",
                    response
                )

            update_waiting_for(
                session_id,
                "llm_followup"
            )

            return {
                "status": "success",
                "intent": waiting_intent,
                "order_id": order_id,
                "refund": refund,
                "response": response
            }

        # -----------------------------------------
        # 7.3 RETURN ELIGIBILITY WORKFLOW
        # -----------------------------------------

        if waiting_intent == "Return Requests":

            eligibility = check_return_eligibility(order_id)

            if not eligibility["eligible"]:

                response = (
                    "Sorry, this order is not eligible for return. "
                    + eligibility["reason"]
                )

                if conversation:

                    add_llm_message(
                        session_id,
                        "assistant",
                        response
                    )

                update_waiting_for(
                    session_id,
                    "llm_followup"
                )

                return {
                    "status": "not_eligible",
                    "intent": waiting_intent,
                    "order_id": order_id,
                    "return_eligibility": eligibility,
                    "response": response
                }

            # Save eligibility information
            if conversation:

                update_collected_info(
                    session_id,
                    {
                        "return_eligibility": eligibility
                    }
                )

            response = (
                "Your order is eligible for return.\n"
                f"Product: {eligibility['product']}\n"
                f"Return window: {eligibility['return_window_days']} days.\n"
                f"Condition: {eligibility['conditions']}\n"
                "Please tell me why you want to return this product."
            )

            if conversation:

                add_llm_message(
                    session_id,
                    "assistant",
                    response
                )

            update_waiting_for(
                session_id,
                "return_reason"
            )

            return {
                "status": "eligible",
                "intent": waiting_intent,
                "order_id": order_id,
                "return_eligibility": eligibility,
                "response": response
            }

        # -----------------------------------------
        # 7.4 GENERAL ORDER LOOKUP
        # -----------------------------------------

        requested_action = (
            conversation or {}
        ).get("requested_action")

        response = (
            "Order details retrieved successfully.\n"
            f"Order ID: {order_id}\n"
            f"Order Status: {order['order_status']}\n"
            f"Payment Status: {order['payment_status']}"
        )

        if requested_action == "replacement":

            response += (
                "\n\nNo replacement request has been created. "
                "Please contact customer support to arrange it."
            )

        if conversation:

            add_llm_message(
                session_id,
                "assistant",
                response
            )

        update_waiting_for(
            session_id,
            "llm_followup"
        )

        return {
            "status": "success",
            "intent": waiting_intent,
            "order_id": order_id,
            "response": response
        }

    # -----------------------------------------
    # 8. HANDLE RETURN REASON
    # -----------------------------------------

    if waiting_for == "return_reason":

        conversation = get_llm_conversation(session_id)

        collected_info = (
            conversation.get("collected_info", {})
            if conversation else {}
        )

        order_id = collected_info.get("order_id")
        eligibility = collected_info.get("return_eligibility")

        if not order_id or not eligibility:

            return {
                "status": "error",
                "response": (
                    "Return information is missing. "
                    "Please start the return process again."
                )
            }

        return_reason = complaint.strip()

        # Stop request
        if is_stop_request(return_reason):

            update_waiting_for(
                session_id,
                "llm_followup"
            )

            return {
                "status": "cancelled",
                "intent": "Return Requests",
                "response": "No problem. No return request was submitted."
            }

        # Cancellation request
        if is_cancellation_request(return_reason):

            update_waiting_for(
                session_id,
                "llm_followup"
            )

            return handle_customer_reply(
                session_id,
                return_reason
            )

        if not return_reason:

            return {
                "status": "error",
                "response": (
                    "Please provide a reason for returning the product."
                )
            }

        if len(return_reason) > 255:

            return {
                "status": "error",
                "response": (
                    "Please provide a shorter return reason "
                    "within 255 characters."
                )
            }

        if conversation:

            add_llm_message(
                session_id,
                "user",
                return_reason
            )

        # Store reason and move to confirmation
        start_return_confirmation(
            session_id,
            order_id,
            return_reason,
            eligibility
        )

        response = (
            f"Your return reason: {return_reason}\n"
            f"Order ID: {order_id}\n"
            "Would you like me to submit this return request? "
            "Please reply Yes or No."
        )

        if conversation:

            add_llm_message(
                session_id,
                "assistant",
                response
            )

        return {
            "status": "awaiting_confirmation",
            "intent": "Return Requests",
            "order_id": order_id,
            "response": response
        }

    # -----------------------------------------
    # 9. HANDLE EXISTING CONVERSATION
    # -----------------------------------------

    if waiting_for is not None:

        return handle_customer_reply(
            session_id,
            complaint
        )

    # -----------------------------------------
    # 10. START NEW COMPLAINT
    # -----------------------------------------

    return start_chatbot(
        complaint,
        session_id
    )


# -----------------------------------------
# CHECK RETURN ELIGIBILITY
# -----------------------------------------

@app.get("/returns/check/{order_id}")
def check_return(order_id: int):

    result = check_return_eligibility(order_id)

    return result


# -----------------------------------------
# CREATE RETURN REQUEST API
# -----------------------------------------

@app.post("/returns/request")
def submit_return_request(request: ReturnRequest):

    result = create_return_request(
        request.order_id,
        request.return_reason
    )

    if not result["success"]:

        raise HTTPException(
            status_code=400,
            detail=result
        )

    return result


# -----------------------------------------
# TRACK REFUND
# -----------------------------------------

@app.get("/refunds/{order_id}")
def track_refund(order_id: int):

    refund = get_refund_details(order_id)

    if refund is None:

        raise HTTPException(
            status_code=404,
            detail="Refund details not found for this order."
        )

    return refund
