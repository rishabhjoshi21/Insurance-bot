import os
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

client = Client(
    os.environ["TWILIO_ACCOUNT_SID"],
    os.environ["TWILIO_AUTH_TOKEN"],
)

numbers = client.incoming_phone_numbers.list(limit=50)

if not numbers:
    print("No Twilio phone numbers found in this account.")
else:
    for number in numbers:
        print("Phone:", number.phone_number)
        print("SID:", number.sid)
        print("Capabilities:", number.capabilities)
        print("Current Voice URL:", number.voice_url)
        print("Trunk SID:", number.trunk_sid)
        print("Voice App SID:", number.voice_application_sid)
        print("-" * 60)