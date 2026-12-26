import json

from classifier import assign_priority, classify_complaint
from database import complaint_exists, save_complaint
from models import build_complaint_json

SCENARIOS = [
    ("Motor wiring is damaged", "Electrical", "High"),
    ("Conveyor belt is making noise", "Mechanical", "Medium"),
    ("Temperature sensor is not responding", "Sensor", "Medium"),
    ("Machine has stopped due to overheating", None, "High"),
    ("Something is wrong with the machine", None, None),
]


def read_env(path=".env"):
    vals = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return vals


def run_tests(use_llm=True):
    cfg = read_env() if use_llm else {}
    api_key = cfg.get("LLM_API_KEY", "")
    base_url = cfg.get("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    model = cfg.get("LLM_MODEL", "openai/gpt-oss-120b")

    results = []
    for complaint, expected_cat, expected_prio in SCENARIOS:
        category = classify_complaint(
            complaint,
            api_key=api_key,
            base_url=base_url,
            model=model,
            use_llm=use_llm and bool(api_key),
        )
        priority = assign_priority(
            complaint,
            api_key=api_key,
            base_url=base_url,
            model=model,
            use_llm=use_llm and bool(api_key),
        )
        record = build_complaint_json(complaint, category, priority)

        existed = complaint_exists(record["complaint"])
        row_id = save_complaint(
            complaint=record["complaint"],
            category=record["category"],
            priority=record["priority"],
            created_at=record["timestamp"],
        )

        cat_ok = True if expected_cat is None else (category == expected_cat)
        prio_ok = True if expected_prio is None else (priority == expected_prio)

        results.append({
            "id": row_id,
            "stored_new": not existed,
            "complaint": complaint,
            "category": category,
            "expected_category": expected_cat or "Any (documented)",
            "priority": priority,
            "expected_priority": expected_prio or "Any (documented)",
            "timestamp": record["timestamp"],
            "passed": cat_ok and prio_ok,
        })

    print(json.dumps(results, indent=2))
    failed = [r for r in results if not r["passed"]]
    print(f"Passed: {len(results) - len(failed)}/{len(results)}")

    with open("outputs/sample_output.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    # flip to False for offline rule-based testing
    run_tests(use_llm=True)
