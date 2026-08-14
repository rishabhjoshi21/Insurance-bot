import os

from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

client = Client(
    os.environ["TWILIO_ACCOUNT_SID"],
    os.environ["TWILIO_AUTH_TOKEN"],
)

phone_number = os.environ["TWILIO_PHONE_NUMBER"]
voice_url = os.environ["TWILIO_VOICE_WEBHOOK_URL"]

numbers = client.incoming_phone_numbers.list(
    phone_number=phone_number,
    limit=1,
)

if not numbers:
    raise RuntimeError(
        f"Twilio phone number not found: {phone_number}"
    )

number = numbers[0]

print("Found:", number.phone_number)
print("Phone SID:", number.sid)
print("Old Voice URL:", number.voice_url)

updated = client.incoming_phone_numbers(
    number.sid
).update(
    voice_url=voice_url,
    voice_method="POST",
)

print("✅ Updated successfully")
print("New Voice URL:", updated.voice_url)