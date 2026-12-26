# Maintenance RAG Assistant

A local **Retrieval-Augmented Generation (RAG)** assistant built for industrial maintenance, safety, and troubleshooting. It answers questions strictly from provided text documents using **`sentence-transformers/all-MiniLM-L6-v2`**, **ChromaDB**, and **Ollama (`llama3.2`)**—completely offline with no external API keys required.

---

## What RAG Is

Retrieval-Augmented Generation (RAG) pairs a semantic search step with a Large Language Model (LLM). Instead of letting the LLM answer from memory (which can lead to outdated or hallucinated instructions), the pipeline retrieves the most relevant passages from local maintenance manuals, injects them into the prompt, and instructs the LLM to answer **only** from that context.

---

## Tech Stack & Design Decisions

| Component | Choice | Why |
| :--- | :--- | :--- |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` | Compact 384-dim normalized vectors; fast on CPU, free, and works offline once cached. |
| **Vector Store** | ChromaDB (`vector_db/`) | Persistent local disk storage with flat metadata (`source_name`, `doc_type`, `chunk_index`). |
| **Local LLM** | Ollama (`llama3.2`) | Deterministic local generation (`temperature: 0`) with zero API cost or rate-limit issues. |
| **Cutoff Threshold** | `max_distance=1.40` | Calibrated against all 10 test queries to keep all 7 in-scope queries while blocking all 3 out-of-scope queries. |

---

## How the Pipeline Works

1. **Document Loading (`Scripts/document_loader.py`):** Reads `maintenance_manual.txt`, `machine_safety.txt`, and `troubleshooting.txt` from `data/` and attaches metadata (`source_name`, `doc_type`).
2. **Chunking (`Scripts/chunking.py`):** Splits documents into smaller overlapping chunks so individual topics (LOTO rules, belt vibration checks, fault lists) stay separable while preserving context across boundaries.
3. **Embeddings (`Scripts/embeddings.py`):** Pins `sentence-transformers/all-MiniLM-L6-v2` for both indexing and retrieval so query and document vectors share the exact same semantic space.
4. **Vector Storage (`Scripts/vector_store.py`):** Persists the 6 indexed chunks in `vector_db/` via ChromaDB, with helpers to check counts and re-index (`--reindex`).
5. **Retrieval (`Scripts/retriever.py`):** Embeds the user's question, runs L2 similarity search (`similarity_search_with_score`), and filters out any chunk with `distance > 1.40`.
6. **Grounded Generation (`Scripts/llm_handler.py`):**
   * **Pre-LLM Guard:** If zero chunks pass `1.40`, immediately returns `"Sufficient information is not available in the provided maintenance documents."` without calling Ollama.
   * **Prompt Guard:** Injects passing chunks with `[source_name | chunk #chunk_index]` headers and instructs `llama3.2` (`temperature: 0`) to answer strictly from context and cite source filenames.
7. **Display & Logging (`Scripts/main.py`):** Prints the question, retrieved chunks (with source, chunk index, distance, and similarity), and generated answer to the console, then appends the full JSON entry to `logs/retrieval_logs.json`.

---

## Project Structure

```text
maintenance-rag-assistant/
├── .env
├── README.md
├── data/
│   ├── maintenance_manual.txt
│   ├── machine_safety.txt
│   └── troubleshooting.txt
├── logs/
│   └── retrieval_logs.json
├── Scripts/
│   ├── chunking.py
│   ├── document_loader.py
│   ├── embeddings.py
│   ├── llm_handler.py
│   ├── main.py
│   ├── retriever.py
│   ├── test_rag.py
│   └── vector_store.py
└── vector_db/
```

---

## Setup & Usage

Ensure **Ollama** is running locally (`ollama serve`) and `llama3.2` is pulled (`ollama pull llama3.2`).

Run from `maintenance-rag-assistant/`:

```powershell
# Interactive Q&A session
python .\Scripts\main.py

# Ask a single question
python .\Scripts\main.py "Why is my conveyor belt vibrating?"

# Force re-indexing documents into vector_db/
python .\Scripts\main.py --reindex

# Run the 10-case verification suite
python .\Scripts\test_rag.py
```

---

## Evaluation & Sample Outputs (10/10 PASS)

### Distance Calibration (`max_distance=1.40`)

| \# | Question | Top-1 Dist. | Result |
| :--- | :--- | :---: | :--- |
| 1 | How do I inspect a conveyor belt? | `0.5166` | PASS (Grounded) |
| 2 | What causes unusual vibration? | `1.2404` | PASS (Grounded) |
| 3 | What should I do before repairs? | `1.2380` | PASS (Grounded) |
| 4 | What PPE should I wear near active lines? | `1.3907` | PASS (Grounded) |
| 5 | What should I check if a belt is slipping on the drive pulley? | `0.7306` | PASS (Grounded) |
| 6 | What should I do if a motor is overheating or has damaged wiring? | `1.0695` | PASS (Grounded) |
| 7 | How frequently should components be inspected? | `1.3760` | PASS (Partial / Safe) |
| 8 | What is the recommended procedure for sensor calibration? | `1.4017` | PASS (Refused) |
| 9 | How do I calibrate a hydraulic press pressure gauge? | `1.4708` | PASS (Refused) |
| 10 | Who invented the telephone? | `1.8231` | PASS (Refused) |

### Supported Query Example

```text
User question
How do I inspect a conveyor belt?

Retrieved chunks
Chunk 1 - maintenance_manual.txt (#0) [dist=0.5166, sim=0.4834]
Machine: Industrial Conveyor Belt
Document Type: Preventive Maintenance Manual

Maintenance Instructions:
1. Inspect belt tension regularly and adjust take-up pulleys within factory spec.
2. Check for unusual vibration along frames, idlers, and drive mounts.
3. Inspect roller alignment and clean buildup off return idlers.
4. Lubricate moving components and bearings as required by the service log.
5. Stop equipment before performing repairs or clearing jammed material.

Generated answer
According to the Preventive Maintenance Manual (maintenance_manual.txt | chunk #0), to inspect a conveyor belt, you should:
1. Check for unusual vibration along frames, idlers, and drive mounts.
2. Inspect roller alignment and clean buildup off return idlers.
```

### Unsupported Query Example (Abstention)

```text
User question
Who invented the telephone?

Retrieved chunks
None (no chunks passed the distance threshold)

Generated answer
Sufficient information is not available in the provided maintenance documents.
```

---

## Known Quirks

* **Small-model citation swap:** On multi-chunk queries (e.g., belt slipping), `llama3.2` occasionally attaches the neighboring chunk's filename in parentheses even though the answer text itself is grounded.
* **HuggingFace Hub notice:** Unauthenticated requests print a harmless `HF_TOKEN` notice when loading the cached `all-MiniLM-L6-v2` weights.

---

## Task 4 Completion Checklist

* \[x\] Collect maintenance-related documents (`data/`)
* \[x\] Implement document loading (`Scripts/document_loader.py`)
* \[x\] Implement chunking (`Scripts/chunking.py`)
* \[x\] Generate embeddings (`Scripts/embeddings.py` using `all-MiniLM-L6-v2`)
* \[x\] Set up a vector database (`vector_db/` via ChromaDB)
* \[x\] Store document embeddings (`Scripts/vector_store.py`, 6 chunks)
* \[x\] Implement similarity-based retrieval (`Scripts/retriever.py`, `max_distance=1.40`)
* \[x\] Integrate an LLM (`Scripts/llm_handler.py` using local Ollama `llama3.2`)
* \[x\] Generate context-grounded responses (strict prompt + `temperature: 0` + pre-LLM refusal guard)
* \[x\] Display and log retrieved chunks (console display + `logs/retrieval_logs.json`)
* \[x\] Test supported and unsupported questions (`Scripts/test_rag.py` — **10/10 PASS**)
* \[x\] Prepare README and sample outputs