import json

from classifier import assign_priority, classify_complaint
from database import get_complaints, init_table, save_complaint
from models import build_complaint_json, save_sample_output


def load_env_file(path=".env"):
    config = {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return config


def get_complaint():
    text = input("Enter maintenance complaint: ").strip()
    return " ".join(text.split())


def run_pipeline(complaint, env_cfg=None):
    cfg = env_cfg if env_cfg is not None else load_env_file()
    api_key = cfg.get("LLM_API_KEY", "")
    base_url = cfg.get("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    model = cfg.get("LLM_MODEL", "qwen/qwen3.8-27b")
    use_llm = bool(api_key)

    category = classify_complaint(
        complaint,
        api_key=api_key,
        base_url=base_url,
        model=model,
        use_llm=use_llm,
    )
    priority = assign_priority(
        complaint,
        api_key=api_key,
        base_url=base_url,
        model=model,
        use_llm=use_llm,
    )

    payload = build_complaint_json(complaint, category, priority)

    init_table()
    row_id = save_complaint(
        complaint=payload["complaint"],
        category=payload["category"],
        priority=payload["priority"],
        created_at=payload["timestamp"],
    )
    payload["id"] = row_id

    save_sample_output(payload)
    return payload


def main():
    complaint = get_complaint()
    if complaint == "":
        print("No complaint entered.")
        return

    env_cfg = load_env_file()
    result = run_pipeline(complaint, env_cfg)

    print("\nProcessed complaint JSON:")
    print(json.dumps(result, indent=4))
    print(f"Saved record #{result['id']} to database/maintenance.db and outputs/sample_output.json.")

    recent = get_complaints(limit=3)
    print(f"Total recent rows fetched: {len(recent)}")


if __name__ == "__main__":
    main()
