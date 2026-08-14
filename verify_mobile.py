import os
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

client = Client(
    os.environ["TWILIO_ACCOUNT_SID"],
    os.environ["TWILIO_AUTH_TOKEN"],
)

# Put YOUR mobile number here in E.164 format.
# Example for India: +919876543210
mobile_number = input("Enter your mobile number with country code: ").strip()

request = client.validation_requests.create(
    phone_number=mobile_number,
    friendly_name="Insurance Bot Test Mobile",
)

print("\nTwilio verification call started.")
print("Number:", request.phone_number)
print("Verification Code:", request.validation_code)
print("Call SID:", request.call_sid)

print("\nANSWER the incoming Twilio verification call")
print("and enter this 6-digit code using your phone keypad:")
print(request.validation_code)