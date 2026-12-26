# Assumptions

## Task 1: Intelligent Maintenance Agent
- Complaints are mapped to a fixed set of maintenance categories and severity/priority levels.
- Exact/normalized text matching in SQLite is sufficient for deduplicating repeat tickets in this demo.
- Local `.env` values are optional when running deterministic/rule-based fallback paths.

## Task 4: Maintenance RAG Assistant
- The knowledge base is limited to the three local manuals in `maintenance-rag-assistant/documents/` (`maintenance_manual.txt`, `machine_safety.txt`, `troubleshooting.txt`).
- Retrieved document chunks are treated as the sole source of truth; unstated procedures or schedules must not be fabricated.
- Ollama runs locally on `http://localhost:11434` with `llama3.2` pulled, so the assistant operates offline without external LLM API keys.
- Questions outside the corpus or above `max_distance=1.40` are treated as unsupported and refused.
