# Trade-offs

| Decision | Alternative Considered | Reason for Selection |
| :--- | :--- | :--- |
| SQLite | PostgreSQL | Zero-server local persistence suited to single-machine grading and deduplication tests. |
| ChromaDB (`vector_db/`) | Pinecone / hosted vector DB | Keeps embeddings and metadata local with no cloud account or network dependency. |
| HuggingFace `all-MiniLM-L6-v2` | Larger cloud embedding models | Fast CPU execution in Windows/VS Code with consistent 384-d vectors across indexing and retrieval. |
| Ollama (`llama3.2`, `temp=0`) | Groq hosted API | Removed Groq after repeated `403` / invalid-key errors; trades peak reasoning speed for offline reliability (with occasional small-model citation swaps). |
| Calibrated L2 cutoff (`1.40`) | Unfiltered top-k or strict `1.05` | `1.40` passes all 7 in-scope queries (max `1.3907`) and blocks all 3 out-of-scope queries (min `1.4017`), though the `0.011` margin is narrow and paired with a prompt refusal backup. |
| Plain relative modules (`Scripts/`) | Heavy agent frameworks / `os` & `pathlib` wrappers | Easier to inspect, debug, and verify during assessment review. |
