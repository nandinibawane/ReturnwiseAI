
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.ml.ml_service import predict_intent
from backend.orders.order_service import get_order_details
from fastapi.middleware.cors import CORSMiddleware
from backend.chatbotf1.chatbot_service import generate_response
from backend.chatbotf1.conversation_service import (
    get_waiting_intent,
    clear_conversation
)
from backend.returns.return_service import check_return_eligibility
from backend.returns.return_request_service import create_return_request
from backend.refunds.refund_service import get_refund_details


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

class ComplaintRequest(BaseModel):
    complaint: str

class ChatRequest(BaseModel):
    complaint: str
    session_id: str

class ReturnRequest(BaseModel):
    order_id: int
    return_reason: str

@app.get("/")
def home():
    return {
        "message": "Welcome to ReturnWise AI API",
        "status": "Running"
    }


@app.post("/predict")
def predict_complaint(request: ComplaintRequest):

    try:
        intent = predict_intent(request.complaint)

        return {
            "complaint": request.complaint,
            "predicted_intent": intent
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/orders/{order_id}")
def read_order(order_id: int):

    order = get_order_details(order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


@app.post("/chat")
def chat(request: ChatRequest):

    session_id = request.session_id
    complaint = request.complaint.strip()

    # Check whether the chatbot is waiting for an order ID
    waiting_intent = get_waiting_intent(session_id)

    if waiting_intent:

        # Validate the order ID
        if not complaint.isdigit():
            return {
                "response": "Please enter a valid numeric order ID."
            }

        order_id = int(complaint)

        # REFUND TRACKING
        if waiting_intent == "Refund Issues":

            refund = get_refund_details(order_id)

            clear_conversation(session_id)

            if refund is None:
                return {
                    "response": f"No refund record was found for order #{order_id}. Please check your return request."
                }

            refund_date = refund["refund_date"]

            if refund_date:
                refund_date = str(refund_date)
            else:
                refund_date = "Not processed yet"

            return {
            "response": {
                "message": f"Here are your refund details for order #{order_id}:",
                "refund_id": refund["refund_id"],
                "order_id": refund["order_id"],
                "refund_amount": float(refund["refund_amount"]),
                "refund_status": refund["refund_status"],
                "refund_date": (
                    str(refund["refund_date"])
                    if refund["refund_date"]
                    else "Not processed yet"
                )
                }
            }
            

        # OTHER ORDER-RELATED QUERIES
        order = get_order_details(order_id)

        clear_conversation(session_id)

        if order is None:
            return {
                "response": f"Order #{order_id} was not found. Please check your order ID."
            }

        return {
            "response": (
                f"Your order #{order_id} is currently {order['order_status']}. "
                f"Payment status: {order['payment_status']}."
            )
        }

    # CLASSIFY A NEW COMPLAINT
    intent = predict_intent(complaint)

    response = generate_response(intent, session_id)

    return {"response": response}



@app.get("/returns/check/{order_id}")
def check_return(order_id: int):

    result = check_return_eligibility(order_id)

    return result    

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

@app.get("/refunds/{order_id}")
def track_refund(order_id: int):
    refund = get_refund_details(order_id)

    if refund is None:
        raise HTTPException(
            status_code=404,
            detail="Refund details not found for this order."
        )

    return refund