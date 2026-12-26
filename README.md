Here is the complete Part 7 GitHub submission package for **`opsflo-ai-developer-assignment`** combining your completed **Task 1 (Maintenance Agent)** and **Task 4 (Maintenance RAG Assistant — Ollama + ChromaDB)**, structured to match the assessment layout and ready to drop into your repository.

---

### 1. Target Repository Layout (`opsflo-ai-developer-assignment/`)

```text
opsflo-ai-developer-assignment/
├── README.md
├── .gitignore
├── requirements.txt
├── task-1-maintenance-agent/
│   ├── README.md
│   ├── requirements.txt
│   ├── main.py
│   ├── classifier.py
│   ├── database.py
│   ├── prompt.py
│   ├── models.py
│   ├── sample_inputs/
│   └── sample_outputs/
├── task-4-rag-assistant/
│   ├── README.md
│   ├── requirements.txt
│   ├──Scripts/
│       ├── main.py
│       ├── document_loader.py
│       ├── chunking.py
│       ├── embeddings.py
│       ├── vector_store.py
│       ├── retriever.py
│       ├── llm_handler.py
│       └── test_rag.py
│   ├── documents/
│   │   ├── maintenance_manual.txt
│   │   ├── machine_safety.txt
│   │   └── troubleshooting.txt
│   └── logs/
│       └── retrieval_logs.json
└── documentation/
    ├── architecture.md
    ├── assumptions.md
    ├── tradeoffs.md
    └── production_improvements.md
```

Note on your existing `maintenance-rag-assistant/Scripts/` folder: if you move the scripts directly into `task-4-rag-assistant/` to match the Part 7 tree, update any local imports (`from Scripts.x` -> `from x`) and keep `documents/` in sync with your three `.txt` manuals.

---

### 2. Root `README.md`

```markdown
# OpsFlo AI Developer Intern Assignment

## Overview
This repository contains my implementation of the **OpsFlo AI Developer Intern Technical Assessment**, covering **Task 1** (Intelligent Maintenance Agent) and **Task 4** (Retrieval-Based AI Assistant / RAG). Both tasks are organized into modular Python files with local persistence, deterministic/grounded guards, and sample inputs, outputs, and logs.

## Selected Tasks
- **Task 1:** Intelligent Maintenance Agent (`task-1-maintenance-agent/`) — rule-based classification, SQLite deduplication, and structured output generation.
- **Task 4:** Retrieval-Based AI Assistant / RAG (`task-4-rag-assistant/`) — local document loading, chunking, ChromaDB vector indexing, calibrated similarity retrieval (`max_distance=1.40`), strict abstention, and Ollama (`llama3.2`) generation.

## Technologies Used
- Python 3
- SQLite (Task 1 deduplication & persistence)
- `sentence-transformers/all-MiniLM-L6-v2` (384-dim normalized embeddings)
- ChromaDB (persistent local vector store)
- Ollama (`llama3.2`, offline local inference at `temperature: 0`)

## Prerequisites
- Python 3.10+ (tested on Windows 11 with VS Code)
- Git
- Ollama installed locally (`ollama serve` and `ollama pull llama3.2`) for Task 4

## Installation
1. Clone the repository:
   ```powershell
   git clone [https://github.com/yash-mk-pawar/opsflo-ai-developer-assignment.git](https://github.com/yash-mk-pawar/opsflo-ai-developer-assignment.git)
   cd opsflo-ai-developer-assignment
   ```
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Configure environment variables (copy `.env.example` to `.env` in `task-4-rag-assistant/` if needed for `OLLAMA_BASE_URL` and `OLLAMA_MODEL`).

## How to Run
- **Task 1:** See `task-1-maintenance-agent/README.md` and run its entrypoint with the files in `sample_inputs/`.
- **Task 4:** See `task-4-rag-assistant/README.md` — run `python main.py --reindex` once to build the vector store, then ask questions via `python main.py "<question>"`.

## Sample Inputs and Outputs
- Task 1 examples live in `task-1-maintenance-agent/sample_inputs/` and `task-1-maintenance-agent/sample_outputs/`.
- Task 4 source manuals live in `task-4-rag-assistant/documents/`, and query/retrieval audit logs are written to `task-4-rag-assistant/logs/retrieval_logs.json`.

## Testing Instructions
- **Task 4 RAG suite (10 test cases, 10/10 PASS on Ollama):**
  ```powershell
  cd task-4-rag-assistant
  python test_rag.py
  ```

## Project Architecture
See `documentation/architecture.md` for end-to-end data flows across both tasks.

## Assumptions and Trade-offs
See `documentation/assumptions.md` and `documentation/tradeoffs.md`.

## Future Improvements
See `documentation/production_improvements.md`.
```
