from backend.complaints.complaint_service import predict_complaint_intent

complaint = "My laptop arrived with a broken screen"

result = predict_complaint_intent(complaint)

print("Customer Complaint:", complaint)
print("Predicted Intent:", result)