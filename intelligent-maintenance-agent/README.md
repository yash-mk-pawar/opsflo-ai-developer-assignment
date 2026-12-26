# 🛠️ Intelligent Maintenance Agent

A lightweight Python CLI tool for Task 1 of the OpsFlo AI Developer Intern assessment. It reads a plain-text maintenance complaint, classifies the issue category and priority using Groq (`openai/gpt-oss-120b`) with a keyword fallback, validates the JSON output with Pydantic, skips duplicate entries, and stores records in SQLite.

## 📁 Project Structure

```text
intelligent-maintenance-agent/
├── main.py                # CLI entry point, .env reader, pipeline runner
├── classifier.py          # Groq API call (urllib) + rule-based fallback
├── prompt.py              # Allowed categories/priorities and prompt templates
├── models.py              # Pydantic schema (ComplaintRecord) + JSON writer
├── database.py            # SQLite setup, duplicate check, insert/query helpers
├── test_complaints.py     # 5-scenario runner, JSON snapshot, dedup DB save
├── requirements.txt       # Python dependencies
├── database/
│   └── maintenance.db     # SQLite database (table: maintenance_complaints)
└── outputs/
    └── sample_output.json # Latest verified test output
```

## ⚙️ Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root (do not commit it to Git):

   ```env
   LLM_API_KEY=your_groq_api_key
   LLM_BASE_URL=https://api.groq.com/openai/v1
   LLM_MODEL=openai/gpt-oss-120b
   ```

## 🚀 Usage

Run the interactive CLI:

```bash
python main.py
```

Run the 5-scenario test suite (saves the snapshot to `outputs/sample_output.json` and inserts only new complaints into SQLite):

```bash
python test_complaints.py
```

*(Set `use_llm=False` in `test_complaints.py` to test the offline keyword fallback without calling Groq.)*

## 🧠 How It Works

* **Classification:** Maps complaints into `Electrical`, `Mechanical`, `Sensor`, or `Unknown`. Uses Groq's `/chat/completions` endpoint via built-in `urllib.request` (`temperature=0`, standard `User-Agent` header). Falls back to keyword matching in `RULES` if the API key is missing or the request fails.
* **Priority Assignment:** Assigns `Low`, `Medium`, or `High` using `.replace("{complaint}", complaint)` in `prompt.py` so braces in input text don't break formatting. Conveyor, motor, and drive noise are explicitly guided to `Medium` unless stated as minor or routine.
* **SQL Storage & Deduplication:** Uses `sqlite3` with `try ... finally` connection cleanup. `complaint_exists()` and `save_complaint()` check `WHERE LOWER(complaint) = LOWER(?)` after stripping whitespace so repeated runs do not create duplicate rows.

## ✅ Live Test Results

All **5/5** scenarios passed on the live Groq (`openai/gpt-oss-120b`) run. Database verification confirmed **6 total rows** in `database/maintenance.db` (1 earlier manual test row plus the 5 scenarios from `test_complaints.py`).

| Complaint | Category | Priority | Expected | Passed |
| :--- | :--- | :--- | :--- | :--- |
| Motor wiring is damaged | Electrical | High | Electrical / High | ✅ Yes |
| Conveyor belt is making noise | Mechanical | Medium | Mechanical / Medium | ✅ Yes |
| Temperature sensor is not responding | Sensor | Medium | Sensor / Medium | ✅ Yes |
| Machine has stopped due to overheating | Unknown | High | Any / High | ✅ Yes |
| Something is wrong with the machine | Unknown | Low | Any / Any | ✅ Yes |

## 📄 Sample Output

Saved in `outputs/sample_output.json`:

```json
[
  {
    "complaint": "Motor wiring is damaged",
    "category": "Electrical",
    "expected_category": "Electrical",
    "priority": "High",
    "expected_priority": "High",
    "timestamp": "2026-12-26T14:13:30.311473+00:00",
    "passed": true
  },
  {
    "complaint": "Conveyor belt is making noise",
    "category": "Mechanical",
    "expected_category": "Mechanical",
    "priority": "Medium",
    "expected_priority": "Medium",
    "timestamp": "2026-12-26T14:13:31.633482+00:00",
    "passed": true
  },
  {
    "complaint": "Temperature sensor is not responding",
    "category": "Sensor",
    "expected_category": "Sensor",
    "priority": "Medium",
    "expected_priority": "Medium",
    "timestamp": "2026-12-26T14:13:32.554886+00:00",
    "passed": true
  },
  {
    "complaint": "Machine has stopped due to overheating",
    "category": "Unknown",
    "expected_category": "Any (documented)",
    "priority": "High",
    "expected_priority": "High",
    "timestamp": "2026-12-26T14:13:33.795512+00:00",
    "passed": true
  },
  {
    "complaint": "Something is wrong with the machine",
    "category": "Unknown",
    "expected_category": "Any (documented)",
    "priority": "Low",
    "expected_priority": "Any (documented)",
    "timestamp": "2026-12-26T14:13:34.801921+00:00",
    "passed": true
  }
]
```

## 🔧 Limitations & Production Ideas

* **Limitations:** Single-label output (cannot tag combined faults), order-dependent fallback rules, local SQLite is not built for high concurrent writes, and `explanation` is not stored as a SQL column yet.
* **Production Improvements:** Move to PostgreSQL with a `UNIQUE` index on normalized complaints, wrap the pipeline in FastAPI with retries and structured logging, standardize all timestamps to UTC (`Z`), and add Slack/email alerts for `High` priority tickets.