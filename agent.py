# agent.py
import asyncio
import logging
from typing import Annotated
from livekit import rtc

from dotenv import load_dotenv
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    llm,
)
from livekit.agents.pipeline import VoicePipelineAgent
from livekit.plugins import deepgram, google, silero

from config import HEALTH_POLICIES, SYSTEM_PROMPT
from summary_exporter import SessionSummaryExporter
# Load API keys from .env
load_dotenv()
import os

print("GOOGLE_API_KEY:", bool(os.getenv("GOOGLE_API_KEY")))
print(
    "GOOGLE_GENAI_USE_VERTEXAI:",
    os.getenv("GOOGLE_GENAI_USE_VERTEXAI")
)
print(
    "GOOGLE_CLOUD_PROJECT:",
    os.getenv("GOOGLE_CLOUD_PROJECT")
)
print(
    "GOOGLE_CLOUD_LOCATION:",
    os.getenv("GOOGLE_CLOUD_LOCATION")
)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gemini-insurance-bot")

asyncio.set_event_loop(asyncio.new_event_loop())


class InsuranceTools(llm.FunctionContext):

    def __init__(self, session_data: dict):
        super().__init__()
        self.session_data = session_data

    @llm.ai_callable(
        description="Save all caller details after the required insurance questions have been answered."
    )
    async def collect_caller_details(
        self,
        caller_name: Annotated[str, "Full name of caller"],
        age: Annotated[int, "Age of primary insured"],
        members_to_cover: Annotated[str, "Who needs insurance"],
        members_count: Annotated[int, "Total number of people to insure"],
        has_senior_citizens: Annotated[
            bool, "True if anyone being covered is age 60 or above"
        ],
        pre_existing_conditions: Annotated[
            str, "Existing conditions such as diabetes or hypertension"
        ] = "None",
        city: Annotated[str, "City of residence"] = "Unknown",
        detected_language: Annotated[
            str, "Language caller is currently speaking"
        ] = "English",
    ) -> str:

        self.session_data.update({
            "caller_name": caller_name,
            "age": age,
            "members_to_cover": members_to_cover,
            "members_count": members_count,
            "has_senior_citizens": has_senior_citizens,
            "pre_existing_conditions": pre_existing_conditions,
            "city": city,
            "detected_language": detected_language,
        })

        logger.info(
            f"Updated Caller Details: {self.session_data}"
        )

        return "Caller insurance profile saved successfully."

    @llm.ai_callable(
        description="Recommend the best health insurance policy using the saved caller profile."
    )
    async def recommend_health_policy(self) -> dict:

        age = self.session_data.get("age")
        members_count = self.session_data.get("members_count")
        has_senior_citizens = self.session_data.get(
            "has_senior_citizens", False
        )

        if age is None or members_count is None:
            return {
                "status": "error",
                "message": "Caller details are incomplete."
            }

        if has_senior_citizens or age >= 60:
            selected_key = "senior_supreme"

        elif members_count > 1:
            selected_key = "family_super_shield"

        else:
            selected_key = "careplus_individual"

        policy = HEALTH_POLICIES[selected_key]

        self.session_data["recommended_policy"] = policy["name"]
        self.session_data["recommendation_reason"] = policy["best_for"]
        self.session_data["coverage_options"] = policy[
            "sum_insured_options"
        ]

        logger.info(
            f"Recommended Policy: {policy['name']}"
        )

        return {
            "status": "success",
            "policy_name": policy["name"],
            "features": policy["key_features"],
            "explanation": policy["best_for"],
            "coverage_options": policy["sum_insured_options"],
        }

async def entrypoint(ctx: JobContext):
    logger.info(f"Connecting to LiveKit Room: {ctx.room.name}")
    await ctx.connect()

    exporter = SessionSummaryExporter(room_name=ctx.room.name)
    tools = InsuranceTools(exporter.session_data)

    initial_chat_ctx = llm.ChatContext()
    initial_chat_ctx.append(
        role="system",
        text=SYSTEM_PROMPT,
    )

    # STT
    stt_service = deepgram.STT(
        model="nova-2",
        language="multi",
    )

    # LLM
    llm_service = google.LLM(
        model="gemini-3.5-flash",
        api_key=os.environ["GOOGLE_API_KEY"],
        vertexai=False,
        temperature=0.3,
    )

    # TTS
    tts_service = deepgram.TTS(
        model="aura-asteria-en"
    )

    agent = VoicePipelineAgent(
        vad=silero.VAD.load(),
        stt=stt_service,
        llm=llm_service,
        tts=tts_service,
        chat_ctx=initial_chat_ctx,
        fnc_ctx=tools,
    )

    @agent.on("user_speech_committed")
    def on_user_speech(msg: llm.ChatMessage):
        if isinstance(msg.content, str):
            logger.info(f"USER: {msg.content}")
            exporter.add_transcript_entry("Caller", msg.content)

    @agent.on("agent_speech_committed")
    def on_agent_speech(msg: llm.ChatMessage):
        if isinstance(msg.content, str):
            logger.info(f"AGENT: {msg.content}")
            exporter.add_transcript_entry("Bot", msg.content)

    agent.start(ctx.room)

    logger.info(
        f"Agent started. Room state: {ctx.room.connection_state}"
    )

    await agent.say(
        "Hello! Welcome to ShieldCare Insurance. "
        "I can assist you in English, Hindi, Marathi, Tamil, or Kannada. "
        "May I know your name and age?",
        allow_interruptions=True,
    )

    try:
        while ctx.room.connection_state in (
            rtc.ConnectionState.CONN_CONNECTED,
            rtc.ConnectionState.CONN_RECONNECTING,
        ):
            await asyncio.sleep(1)

    except Exception:
        logger.exception("Error while maintaining LiveKit session")

    finally:
        exporter.save_session_summary()
        logger.info(
            "Session ended and transcript exported successfully."
        )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))