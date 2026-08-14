import os
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

client = Client(
    os.environ["TWILIO_ACCOUNT_SID"],
    os.environ["TWILIO_AUTH_TOKEN"],
)

caller_ids = client.outgoing_caller_ids.list(limit=50)

print("\n===== VERIFIED NUMBERS =====")

if not caller_ids:
    print("No verified caller IDs found.")
else:
    for caller in caller_ids:
        print("Phone:", caller.phone_number)
        print("Name:", caller.friendly_name)
        print("SID:", caller.sid)
        print("-" * 50)