import os

from dotenv import load_dotenv
from fastapi import FastAPI, Response
from twilio.twiml.voice_response import VoiceResponse

load_dotenv()

app = FastAPI()


@app.get("/")
def health():
    return {"status": "ok"}


@app.api_route("/twilio/voice", methods=["GET", "POST"])
def incoming_voice_call():
    phone_number = os.environ["TWILIO_PHONE_NUMBER"]
    sip_endpoint = os.environ["LIVEKIT_SIP_ENDPOINT"]

    sip_uri = (
        f"sip:{phone_number}@{sip_endpoint};transport=tcp"
    )

    response = VoiceResponse()

    dial = response.dial()
    dial.sip(sip_uri)

    return Response(
        content=str(response),
        media_type="application/xml",
    )