import json
from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field

CATEGORIES = ("Electrical", "Mechanical", "Sensor", "Unknown")
PRIORITIES = ("Low", "Medium", "High")


class ComplaintRecord(BaseModel):
    complaint: str = Field(min_length=1)
    category: Literal["Electrical", "Mechanical", "Sensor", "Unknown"]
    priority: Literal["Low", "Medium", "High"]
    explanation: str = ""
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def build_complaint_json(complaint, category, priority, explanation=""):
    record = ComplaintRecord(
        complaint=" ".join(complaint.strip().split()),
        category=category,
        priority=priority,
        explanation=explanation.strip(),
    )
    return json.loads(record.model_dump_json())


def save_sample_output(payload, path="outputs/sample_output.json"):
    # write a fresh copy for quick inspection
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4)
