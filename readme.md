# ShieldCare Multilingual Health Insurance Voice Agent

A production-style multilingual voice assistant for a health insurance company, built in Python using **LiveKit** for real-time voice orchestration, **Deepgram** for speech recognition, **Google Gemini** for conversational reasoning and function calling, and **Twilio** for inbound phone-call integration.

The assistant, **Astra**, speaks with callers, automatically detects the language being used, collects health-insurance requirements, applies deterministic policy-selection rules, explains the recommendation, and writes a structured session summary containing the transcript and final recommendation.

---

## 1. Project Objective

The goal of this project is to demonstrate an end-to-end AI voice-agent workflow for an insurance company.

The bot is designed to:

- receive a caller through a browser/LiveKit room or Twilio phone number,
- greet the caller naturally,
- automatically detect and follow the caller's language,
- collect relevant insurance details,
- ask basic health-screening questions,
- select the most suitable health-insurance policy,
- explain why that policy is appropriate,
- preserve the complete conversation transcript, and
- export the final recommendation as structured JSON.

The selected insurance domain for this implementation is **Health Insurance**.

---

## 2. Assignment Requirements Covered

| Requirement                  | Implementation                                          |
| ---------------------------- | ------------------------------------------------------- |
| Python voice bot             | LiveKit Agents + Python                                 |
| Insurance type               | Health Insurance                                        |
| Collect caller details       | Function-calling tool + session state                   |
| Ask relevant questions       | Prompt-controlled underwriting flow                     |
| Recommend best policy        | Deterministic Python policy-selection rules             |
| Explain recommendation       | Gemini generates a concise explanation from tool output |
| English                      | Supported                                               |
| Hindi                        | Supported by STT/LLM flow                               |
| Marathi                      | Supported by STT/LLM flow                               |
| Tamil                        | Supported by STT/LLM flow                               |
| Kannada                      | Supported by STT/LLM flow                               |
| Automatic language switching | Gemini prompt + multilingual STT                        |
| Twilio inbound integration   | Twilio Voice webhook -> SIP -> LiveKit                  |
| Transcript                   | Exported per session                                    |
| Final recommendation         | Exported per session                                    |
| Containerizable              | Dockerfile-supported deployment                         |
| README / setup instructions  | Included here                                           |
| Environment template         | `.env.example` recommended below                        |

> **TTS note:** The original working prototype used an English Deepgram Aura voice. For a production submission where spoken output must be fully native in Hindi, Marathi, Tamil, and Kannada, use a multilingual TTS provider/voice that explicitly supports all five required languages.

---

## 3. High-Level Architecture

```text
                         +------------------+
 Incoming Phone Call --->|      Twilio      |
                         +--------+---------+
                                  |
                                  | Voice Webhook / SIP
                                  v
                         +------------------+
                         |     LiveKit      |
                         |   Voice Room     |
                         +--------+---------+
                                  |
                                  | Audio
                                  v
                         +------------------+
                         |    Deepgram      |
                         | Multilingual STT |
                         +--------+---------+
                                  |
                                  | Transcript
                                  v
                         +------------------+
                         | Google Gemini    |
                         | Conversation +   |
                         | Function Calling |
                         +--------+---------+
                                  |
                                  | Tool Calls
                                  v
              +-----------------------------------------+
              |          Python Insurance Logic         |
              |                                         |
              |  collect_caller_details()               |
              |  recommend_health_policy()              |
              +----------------------+------------------+
                                     |
                                     | Recommendation
                                     v
                         +------------------+
                         |       TTS        |
                         +--------+---------+
                                  |
                                  v
                                Caller

                     + Session transcript JSON
                     + Final policy recommendation
```

---

## 4. Core Technologies

### Python

The bot and supporting services are implemented in Python.

### LiveKit Agents

LiveKit handles real-time voice orchestration, including:

- room connectivity,
- microphone/audio streams,
- voice activity detection,
- STT integration,
- LLM streaming,
- TTS playback,
- interruptions,
- function calling, and
- SIP participant routing.

### Deepgram

Deepgram is used as the speech-to-text provider.

The bot uses a multilingual STT configuration so callers do not need to explicitly select a language.

### Google Gemini

Gemini is the conversational reasoning layer.

It is responsible for:

- understanding caller intent,
- detecting conversation language,
- maintaining a natural conversation,
- deciding when required details have been collected,
- invoking Python tools,
- and explaining the policy recommendation.

The actual policy-selection logic remains in Python rather than being invented by the LLM.

### Twilio

Twilio provides the public PSTN phone number.

For inbound calls, the flow is:

```text
Caller -> Twilio Number -> Voice Webhook -> TwiML <Dial><Sip> -> LiveKit SIP
```

### FastAPI

A small FastAPI service exposes the Twilio Voice webhook and returns the TwiML required to dial the LiveKit SIP endpoint.

---

## 5. Insurance Policies

The demo contains three predefined ShieldCare health-insurance products.

### ShieldCare Individual Essential

Designed primarily for younger callers requiring individual coverage.

Example features:

- hospitalization cover,
- day-care procedures,
- annual health checkup,
- affordable baseline protection.

### ShieldCare Family Super Shield

Designed for callers covering more than one family member.

Example features:

- family floater coverage,
- maternity/newborn benefits,
- restoration benefit,
- cashless network hospitals.

### ShieldCare Senior Supreme

Designed for senior citizens or plans covering members aged 60+.

Example features:

- senior-focused coverage,
- shorter waiting period for pre-existing diseases,
- AYUSH treatment,
- organ-donor expense coverage.

---

## 6. Policy Recommendation Logic

The policy selection is deterministic and implemented in Python.

Conceptually:

```python
if has_senior_citizens or age >= 60:
    policy = "ShieldCare Senior Supreme"
elif members_count > 1:
    policy = "ShieldCare Family Super Shield"
else:
    policy = "ShieldCare Individual Essential"
```

This design intentionally separates responsibilities:

```text
Gemini
  -> understands the conversation
  -> gathers information
  -> calls tools
  -> explains the result

Python
  -> stores caller data
  -> applies business rules
  -> returns the authoritative policy recommendation
```

This reduces hallucination risk and makes the recommendation logic testable and auditable.

---

## 7. Conversation Flow

A typical conversation follows this sequence.

### Step 1 - Greeting

Astra greets the caller and asks for their name and age.

Example:

```text
Astra:
Hello! Welcome to ShieldCare Insurance.
May I know your name and age?
```

### Step 2 - Coverage Requirement

The bot asks who needs insurance coverage.

Possible answers include:

- self,
- spouse,
- children,
- parents,
- complete family.

The bot derives:

- total number of people to cover,
- whether senior citizens are included.

### Step 3 - Health Screening

The bot asks whether the caller or covered members have pre-existing conditions such as:

- diabetes,
- hypertension,
- asthma,
- heart disease.

### Step 4 - Location

The bot asks for the caller's city.

### Step 5 - Save Caller Profile

Gemini invokes:

```text
collect_caller_details(...)
```

The collected information is stored in session state.

### Step 6 - Recommend Policy

Gemini invokes:

```text
recommend_health_policy()
```

The Python business rules select the appropriate policy.

### Step 7 - Explain Recommendation

Astra explains:

- policy name,
- why it matches the caller,
- important features,
- coverage options.

### Step 8 - Close

The bot asks whether the caller has any additional questions and closes the call politely.

---

## 8. Automatic Language Detection

The bot supports:

- English,
- Hindi,
- Marathi,
- Tamil,
- Kannada.

The caller is **not asked to manually choose a language**.

Instead:

1. multilingual STT transcribes the caller,
2. Gemini identifies the language being used,
3. Astra responds in the same language,
4. if the caller changes language mid-session, Astra changes with them.

Mixed-language conversations such as Hinglish are also supported by the conversational prompt.

---

## 9. Project Structure

A recommended repository layout is:

```text
insurance-bot/
|
|-- agent.py
|-- config.py
|-- summary_exporter.py
|-- twilio_webhook.py
|-- configure_twilio.py
|
|-- requirements.txt
|-- .env
|-- .env.example
|-- .gitignore
|-- .dockerignore
|-- Dockerfile
|-- README.md
|
|-- telephony/
|   |-- inbound-trunk.json
|   `-- dispatch-rule.json
|
`-- sessions/
    `-- session_<room-id>.json
```

---

## 10. Prerequisites

Install the following before running the project:

- Python 3.11+ recommended,
- pip,
- LiveKit CLI,
- a LiveKit Cloud project,
- Deepgram API key,
- Google Gemini API key,
- Twilio Account SID,
- Twilio Auth Token,
- Twilio voice-capable phone number.

For local Twilio testing, a public HTTPS endpoint is also needed. A temporary tunnel such as Cloudflare Quick Tunnel can be used.

---

## 11. Environment Variables

Create a `.env` file in the project root.

Example:

```env
# -----------------------------------
# LiveKit
# -----------------------------------
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

# -----------------------------------
# Deepgram
# -----------------------------------
DEEPGRAM_API_KEY=your_deepgram_api_key

# -----------------------------------
# Google Gemini
# -----------------------------------
GOOGLE_API_KEY=your_google_api_key

# Set to false when using Gemini Developer API
GOOGLE_GENAI_USE_VERTEXAI=false

# -----------------------------------
# Twilio
# -----------------------------------
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX

# Public FastAPI webhook URL
TWILIO_VOICE_WEBHOOK_URL=https://example.trycloudflare.com/twilio/voice

# -----------------------------------
# LiveKit SIP
# -----------------------------------
LIVEKIT_SIP_ENDPOINT=your-project-id.sip.livekit.cloud
```

Never commit real credentials.

A safe `.env.example` should contain only placeholder values.

---

## 12. Install Dependencies

Create and activate a virtual environment if desired.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

For the webhook components specifically:

```powershell
python -m pip install fastapi uvicorn twilio python-dotenv
```

For a reproducible submission, generate `requirements.txt` from the known-working environment:

```powershell
python -m pip freeze > requirements.txt
```

---

## 13. Running the Voice Agent Locally

Start the LiveKit worker:

```powershell
python agent.py dev
```

The worker connects to LiveKit and waits for a room/job.

For production/container execution:

```powershell
python agent.py start
```

---

## 14. Running the Twilio Webhook

The webhook service returns TwiML that tells Twilio to forward the inbound call to LiveKit SIP.

Start the webhook:

```powershell
python -m uvicorn twilio_webhook:app --host 0.0.0.0 --port 8000
```

Health endpoint:

```text
http://localhost:8000/
```

Expected response:

```json
{ "status": "ok" }
```

Voice endpoint:

```text
http://localhost:8000/twilio/voice
```

It returns TwiML similar to:

```xml
<Response>
    <Dial>
        <Sip>
            sip:+1XXXXXXXXXX@PROJECT_ID.sip.livekit.cloud;transport=tcp
        </Sip>
    </Dial>
</Response>
```

---

## 15. Exposing the Local Webhook

Twilio cannot call `localhost`, so expose port `8000` through a public HTTPS endpoint.

Example with Cloudflare Quick Tunnel:

```powershell
cloudflared tunnel --url http://localhost:8000
```

Cloudflare returns a temporary URL such as:

```text
https://random-example.trycloudflare.com
```

Set:

```env
TWILIO_VOICE_WEBHOOK_URL=https://random-example.trycloudflare.com/twilio/voice
```

Quick Tunnel URLs usually change when the tunnel is restarted, so update the environment variable and Twilio configuration whenever a new URL is generated.

---

## 16. Configure Twilio Programmatically

The project does not require manual Twilio Console access if an Account SID and Auth Token are available.

`configure_twilio.py` can:

1. authenticate through the Twilio REST API,
2. locate the configured incoming phone number,
3. update its Voice URL,
4. set the Voice webhook method to POST.

After updating `.env`, run:

```powershell
python configure_twilio.py
```

Expected output resembles:

```text
Found: +1XXXXXXXXXX
Updated successfully
New Voice URL:
https://random-example.trycloudflare.com/twilio/voice
```

---

## 17. LiveKit SIP Configuration

### Inbound Trunk

Create an inbound SIP trunk for the Twilio number.

Example `telephony/inbound-trunk.json`:

```json
{
  "trunk": {
    "name": "ShieldCare Twilio Inbound",
    "numbers": ["+1XXXXXXXXXX"]
  }
}
```

Create it using:

```powershell
lk sip inbound create telephony/inbound-trunk.json
```

List configured trunks:

```powershell
lk sip inbound list
```

Do not create multiple inbound trunks using the same number unless the routing rules explicitly distinguish them.

### Dispatch Rule

Example `telephony/dispatch-rule.json`:

```json
{
  "dispatch_rule": {
    "name": "ShieldCare Incoming Calls",
    "rule": {
      "dispatchRuleIndividual": {
        "roomPrefix": "insurance-call-"
      }
    }
  }
}
```

Create it with:

```powershell
lk sip dispatch create telephony/dispatch-rule.json --trunks "YOUR_TRUNK_ID"
```

Each inbound call then receives its own LiveKit room, for example:

```text
insurance-call-abc123
```

This maps naturally to the per-room transcript exporter.

---

## 18. Full Local End-to-End Test

Keep three terminals running.

### Terminal 1 - Voice Agent

```powershell
python agent.py dev
```

### Terminal 2 - Twilio Webhook

```powershell
python -m uvicorn twilio_webhook:app --host 0.0.0.0 --port 8000
```

### Terminal 3 - HTTPS Tunnel

```powershell
cloudflared tunnel --url http://localhost:8000
```

Then:

1. update `TWILIO_VOICE_WEBHOOK_URL` if the tunnel URL changed,
2. run `python configure_twilio.py`,
3. call the Twilio phone number,
4. watch Terminal 2 for `POST /twilio/voice ... 200 OK`,
5. watch Terminal 1 for creation of a new LiveKit call/room,
6. converse with Astra,
7. end the session,
8. inspect the generated JSON in `sessions/`.

---

## 19. Session Output

Every session is exported to:

```text
sessions/session_<room-name>.json
```

Example:

```json
{
  "room_id": "insurance-call-abc123",
  "timestamp": "2026-08-14T15:00:00",
  "caller_name": "Alice",
  "age": 28,
  "members_to_cover": "Self and Spouse",
  "members_count": 2,
  "has_senior_citizens": false,
  "pre_existing_conditions": "None",
  "city": "Bangalore",
  "detected_language": "English",
  "recommended_policy": "ShieldCare Family Super Shield",
  "recommendation_reason": "Families looking for comprehensive maternity, pediatric, and hospital refill cover.",
  "coverage_options": ["10 Lakhs", "25 Lakhs", "50 Lakhs"],
  "transcripts": [
    {
      "time": "15:01:20",
      "speaker": "Bot",
      "text": "Hello! Welcome to ShieldCare Insurance."
    },
    {
      "time": "15:01:25",
      "speaker": "Caller",
      "text": "My name is Alice and I am 28."
    }
  ]
}
```

This satisfies the assignment requirement for both:

- transcript output,
- final recommendation output.

---

## 20. Docker

A recommended Dockerfile is:

```dockerfile
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN useradd --create-home appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/sessions \
    && chown -R appuser:appuser /app

USER appuser

CMD ["python", "agent.py", "start"]
```

Build:

```powershell
docker build -t shieldcare-voice-agent .
```

Run:

```powershell
docker run --env-file .env shieldcare-voice-agent
```

For production deployment, the Twilio webhook can be deployed as a separate service or included in a single deployment using a process manager/orchestrator.

---

## 21. Recommended `.gitignore`

```gitignore
.env
.env.*
!.env.example

__pycache__/
*.pyc

.venv/
venv/

sessions/*.json

.idea/
.vscode/
```

---

## 22. Twilio Trial-Account Limitation Encountered During Testing

During PSTN testing, the supplied Twilio account was identified as a **trial account**.

Inbound calls reached Twilio successfully, but Twilio returned error:

```text
21264
```

The call status was:

```text
Direction: inbound
Status: failed
Duration: 0
```

The account had one previously verified caller ID, while the mobile number used for testing was not verified.

An attempt to add another verified caller ID programmatically resulted in:

```text
Twilio error 10002
Placing verification calls is not supported on trial accounts.
```

Therefore, an end-to-end PSTN call on this particular Twilio trial account can only be tested from an already verified caller ID, or after the account owner upgrades/configures the account appropriately.

This limitation is imposed by the Twilio account and is **not a limitation of the LiveKit, webhook, SIP, or insurance-bot implementation**.

The integration itself includes:

- Twilio phone number provisioning,
- programmatic Voice URL configuration,
- FastAPI TwiML webhook,
- public HTTPS routing,
- LiveKit inbound SIP trunk,
- LiveKit SIP dispatch rule,
- per-call LiveKit room creation design.

---

## 23. Troubleshooting

### `uvicorn` command not found

Use:

```powershell
python -m pip install uvicorn fastapi
python -m uvicorn twilio_webhook:app --host 0.0.0.0 --port 8000
```

### `lk` command not found

Install the LiveKit CLI and open a fresh terminal.

### Duplicate inbound trunk error

If LiveKit reports conflicting inbound SIP trunks for the same number, list existing trunks:

```powershell
lk sip inbound list
```

Reuse or update the existing trunk instead of creating a duplicate.

### Cloudflare DNS timeout

If `cloudflared` reports a DNS resolver timeout:

- test another network/mobile hotspot,
- disable VPN temporarily,
- check DNS resolution,
- retry the tunnel.

### Twilio call status is `failed`

Inspect recent calls and Twilio Monitor Alerts through the REST API.

A call that fails before a child `<Dial><Sip>` call is created usually indicates a Twilio-side restriction or webhook issue rather than a LiveKit agent failure.

### Gemini returns HTTP 404

Check:

- `GOOGLE_API_KEY`,
- whether Vertex AI was enabled unintentionally,
- `GOOGLE_GENAI_USE_VERTEXAI`,
- the configured Gemini model,
- versions of `livekit-plugins-google` and `google-genai`.

For Gemini Developer API usage, explicitly setting `vertexai=False` can prevent accidental Vertex routing.

---

## 24. Security Notes

Never commit:

- Twilio Auth Token,
- LiveKit API secret,
- Google API key,
- Deepgram API key,
- `.env`,
- service-account credential files.

Use `.env.example` with placeholders for submission.

If any credential is accidentally exposed during debugging, rotate/revoke it before deployment or sharing the repository.

---

## 25. Future Improvements

Possible extensions include:

- fully multilingual TTS for all five assignment languages,
- WhatsApp/SMS policy brochure delivery,
- persistent database storage instead of JSON files,
- policy quotation/premium calculator,
- OTP-based customer verification,
- CRM integration,
- call analytics dashboard,
- sentiment detection,
- human-agent escalation,
- call recording with consent,
- policy inventory loaded from a database/API,
- richer underwriting rules,
- unit/integration tests,
- observability and tracing,
- production deployment of the webhook instead of a local tunnel.

---

## 26. Demo Summary

The project demonstrates a complete AI voice-agent architecture where:

```text
Caller speaks
    -> STT transcribes
    -> Gemini understands
    -> Python validates and recommends
    -> Gemini explains
    -> TTS responds
    -> transcript and policy recommendation are stored
```

For phone-based operation:

```text
PSTN Caller
    -> Twilio
    -> FastAPI/TwiML
    -> LiveKit SIP
    -> Astra Insurance Agent
```

The implementation intentionally keeps **business decisions deterministic in Python** while using the LLM for language understanding and natural conversation, providing a cleaner and safer architecture for an insurance-domain voice assistant.
