from chatbotf1.recovery_service import detect_recovery_request

print(detect_recovery_request("I don't know"))
print(detect_recovery_request("I can't find it"))
print(detect_recovery_request("My order is delayed"))