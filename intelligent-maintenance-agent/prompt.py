ALLOWED_CATEGORIES = ["Electrical", "Mechanical", "Sensor", "Unknown"]
ALLOWED_PRIORITIES = ["Low", "Medium", "High"]

CLASSIFY_PROMPT = """You are an industrial maintenance assistant.
Pick ONE category from: Electrical, Mechanical, Sensor, Unknown.
If it is unclear, pick Unknown. Do not make up new categories.

Complaint:
{complaint}

Reply with only the category name."""

PRIORITY_PROMPT = """Check this maintenance complaint and pick ONE priority: Low, Medium, or High.
Consider safety risk, downtime, production impact, and fault severity.
- High: equipment stopped, electrical hazard, burning/smoke/fire, severe overheating, damaged/failed critical parts
- Medium: conveyor/motor/drive noise, vibration, slower operation, leak, drift, unresponsive/missing sensor reading
- Low: cosmetic issue or explicitly minor/routine check

Complaint:
{complaint}

Reply with only Low, Medium, or High."""


def make_prompt(complaint):
    return CLASSIFY_PROMPT.replace("{complaint}", complaint)


def make_priority_prompt(complaint):
    return PRIORITY_PROMPT.replace("{complaint}", complaint)
