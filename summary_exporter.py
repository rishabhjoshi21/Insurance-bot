# summary_exporter.py
import json
import os
from datetime import datetime
from typing import List, Dict

class SessionSummaryExporter:
    def __init__(self, room_name: str, output_dir: str = "sessions"):
        self.room_name = room_name
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.session_data: Dict = {
            "room_id": room_name,
            "timestamp": datetime.utcnow().isoformat(),

            "caller_name": "Not Provided",
            "age": None,

            "members_to_cover": "Not Provided",
            "members_count": None,
            "has_senior_citizens": False,

            "pre_existing_conditions": "None",
            "city": "Not Provided",

            "detected_language": "Unknown",

            "recommended_policy": "None",
            "recommendation_reason": "N/A",
            "coverage_options": [],

            "transcripts": []
        }

    def add_transcript_entry(self, speaker: str, text: str):
        if text and text.strip():
            self.session_data["transcripts"].append({
                "time": datetime.utcnow().strftime("%H:%M:%S"),
                "speaker": speaker,
                "text": text.strip()
            })

    def save_session_summary(self):
        filepath = os.path.join(self.output_dir, f"session_{self.room_name}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.session_data, f, indent=2, ensure_ascii=False)
        return filepath