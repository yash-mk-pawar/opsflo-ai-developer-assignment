# Production Improvements

| Task | Planned Production Upgrades |
| :--- | :--- |
| **Task 1: Intelligent Maintenance Agent** | Add authentication and RBAC, immutable audit logs, PostgreSQL with row-level locking, semantic/fuzzy deduplication, and human-in-the-loop approval for critical/LOTO tickets. |
| **Task 4: Maintenance RAG Assistant** | Add hybrid BM25 + dense retrieval with a cross-encoder reranker to widen the in/out-of-scope margin, enforce structured chunk-ID citations validated against retrieved hits, version documents/embeddings on updates, add automated `pytest` CI checks, and rotate `logs/retrieval_logs.json`. |
