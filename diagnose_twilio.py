import os
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

client = Client(
    os.environ["TWILIO_ACCOUNT_SID"],
    os.environ["TWILIO_AUTH_TOKEN"],
)

TARGET_CALL_SID = "CAe107da1aa909b5aa0498d05fac42bbc0"

print("\n===== CALL =====")

call = client.calls(TARGET_CALL_SID).fetch()

print("SID:", call.sid)
print("Status:", call.status)
print("Direction:", call.direction)
print("To:", call.to)
print("Duration:", call.duration)

print("\n===== CHILD CALLS CREATED BY <Dial> =====")

try:
    children = client.calls.list(
        parent_call_sid=TARGET_CALL_SID,
        limit=20,
    )

    if not children:
        print("No child call found.")
    else:
        for child in children:
            print(
                "SID:", child.sid,
                "| Direction:", child.direction,
                "| Status:", child.status,
                "| To:", child.to,
                "| Parent:", child.parent_call_sid,
            )
except Exception as e:
    print("Child-call lookup error:", e)

print("\n===== RECENT TWILIO ALERTS =====")

alerts = client.monitor.v1.alerts.list(limit=50)

matched = False

for alert in alerts:
    resource_sid = getattr(alert, "resource_sid", None)

    # Match this call where possible, but also show recent errors
    if resource_sid == TARGET_CALL_SID or getattr(alert, "log_level", "") == "error":
        matched = True

        print("\nAlert SID:", alert.sid)
        print("Error Code:", getattr(alert, "error_code", None))
        print("Text:", getattr(alert, "alert_text", None))
        print("Resource SID:", resource_sid)
        print("Request URL:", getattr(alert, "request_url", None))
        print("Generated:", getattr(alert, "date_generated", None))

        # Fetch full alert because request/response bodies
        # are only included on individual Alert resources.
        try:
            full = client.monitor.v1.alerts(alert.sid).fetch()

            print("Request Method:", getattr(full, "request_method", None))
            print("Response Body:", getattr(full, "response_body", None))
            print("More Info:", getattr(full, "more_info", None))
        except Exception as e:
            print("Full alert fetch error:", e)

if not matched:
    print("No matching/recent error alerts found.")