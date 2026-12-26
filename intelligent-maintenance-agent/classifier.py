import json
from urllib import error, request

from prompt import ALLOWED_CATEGORIES, ALLOWED_PRIORITIES, make_priority_prompt, make_prompt

RULES = {
    "Electrical": ["wiring", "wire", "short", "spark", "fuse", "breaker", "voltage", "burning smell"],
    "Mechanical": ["belt", "bearing", "gear", "roller", "chain", "jam", "vibration", "noise", "leaking"],
    "Sensor": ["sensor", "reading", "calibration", "probe", "thermistor", "displaying", "telemetry"],
}

HIGH_WORDS = [
    "stopped", "shut down", "burning", "smoke", "fire",
    "spark", "hazard", "overheating", "shock", "damaged", "broken", "failed",
]
MED_WORDS = [
    "slow", "reduced", "efficiency", "vibration", "noise",
    "leak", "drift", "missing reading", "not responding", "no reading", "unresponsive",
]


def _post_chat(prompt_text, api_key, base_url, model, timeout=25):
    body = json.dumps({
        "model": model,
        "temperature": 0,
        "messages": [{"role": "user", "content": prompt_text}],
    }).encode("utf-8")

    req = request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
        method="POST",
    )

    with request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    return data["choices"][0]["message"]["content"]


def classify_rules(complaint):
    text = complaint.lower()
    for category, words in RULES.items():
        if any(w in text for w in words):
            return category
    return "Unknown"


def _clean_category(raw):
    cleaned = raw.strip().strip('"').strip("'").title()
    if cleaned in ALLOWED_CATEGORIES:
        return cleaned
    for cat in ALLOWED_CATEGORIES:
        if cat.lower() in raw.lower():
            return cat
    return "Unknown"


def classify_llm(complaint, api_key, base_url, model):
    content = _post_chat(make_prompt(complaint), api_key, base_url, model)
    return _clean_category(content)


def classify_complaint(complaint, api_key="", base_url="https://api.groq.com/openai/v1", model="openai/gpt-oss-120b", use_llm=True):
    text = " ".join(complaint.strip().split())
    if not text:
        return "Unknown"

    if use_llm and api_key:
        try:
            return classify_llm(text, api_key, base_url, model)
        except error.HTTPError as err:
            detail = err.read().decode("utf-8", errors="replace")
            print(f"Category LLM failed ({err.code}): {detail}")
            return classify_rules(text)
        except Exception as err:
            print("Category LLM failed, using rules:", err)
            return classify_rules(text)

    return classify_rules(text)


def priority_rules(complaint):
    text = complaint.lower()
    if any(w in text for w in HIGH_WORDS):
        return "High"
    if any(w in text for w in MED_WORDS):
        return "Medium"
    return "Low"


def _clean_priority(raw):
    cleaned = raw.strip().strip('"').strip("'").title()
    if cleaned in ALLOWED_PRIORITIES:
        return cleaned
    for level in ALLOWED_PRIORITIES:
        if level.lower() in raw.lower():
            return level
    return "Medium"


def assign_priority_llm(complaint, api_key, base_url, model):
    raw = _post_chat(make_priority_prompt(complaint), api_key, base_url, model)
    return _clean_priority(raw)


def assign_priority(complaint, api_key="", base_url="https://api.groq.com/openai/v1", model="openai/gpt-oss-120b", use_llm=True):
    text = " ".join(complaint.strip().split())
    if not text:
        return "Low"

    if use_llm and api_key:
        try:
            return assign_priority_llm(text, api_key, base_url, model)
        except error.HTTPError as err:
            detail = err.read().decode("utf-8", errors="replace")
            print(f"Priority LLM failed ({err.code}): {detail}")
            return priority_rules(text)
        except Exception as err:
            print("Priority LLM failed, using rules:", err)
            return priority_rules(text)

    return priority_rules(text)
