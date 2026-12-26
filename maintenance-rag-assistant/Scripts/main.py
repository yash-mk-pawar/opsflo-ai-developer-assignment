from datetime import datetime
import json

from chunking import chunk_documents
from document_loader import load_maintenance_documents
from llm_handler import DEFAULT_PROVIDER, answer_question
from retriever import DEFAULT_MAX_DISTANCE, DEFAULT_TOP_K
from vector_store import get_stored_count, index_documents

LOG_FILE_PATH = "logs/retrieval_logs.json"


def print_qa_result(result):
    print("\nUser question")
    print(result["question"])

    print("\nRetrieved chunks")
    hits = result.get("hits", [])
    if not hits:
        print("None (no chunks passed the distance threshold)")
    else:
        for i, h in enumerate(hits, start=1):
            source_name = h.get("source_name", "unknown")
            chunk_idx = h.get("chunk_index", -1)
            dist = h.get("distance", "n/a")
            sim = h.get("similarity", "n/a")
            print(f"Chunk {i} - {source_name} (#{chunk_idx}) [dist={dist}, sim={sim}]")
            print(h.get("text", ""))

    print("\nGenerated answer")
    print(result.get("answer", ""))


def log_retrieval_record(result, log_path=LOG_FILE_PATH):
    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "provider": result.get("provider", DEFAULT_PROVIDER),
        "question": result.get("question", ""),
        "retrieved_chunks": [
            {
                "source_name": h.get("source_name", "unknown"),
                "doc_type": h.get("doc_type", "unknown"),
                "chunk_index": h.get("chunk_index", -1),
                "distance": h.get("distance"),
                "similarity": h.get("similarity"),
                "text": h.get("text", ""),
            }
            for h in result.get("hits", [])
        ],
        "generated_answer": result.get("answer", ""),
    }

    records = []
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            raw = f.read().strip()
            if raw:
                loaded = json.loads(raw)
                if isinstance(loaded, list):
                    records = loaded
    except (FileNotFoundError, json.JSONDecodeError):
        records = []

    records.append(entry)

    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    return entry


def run_cli(question=None, reindex=False, top_k=DEFAULT_TOP_K, max_distance=DEFAULT_MAX_DISTANCE):
    if reindex or get_stored_count() == 0:
        docs = load_maintenance_documents()
        chunks = chunk_documents(docs)
        count = index_documents(chunks, reset=True)
        print(f"Indexed {count} chunks into vector_db.")

    if question:
        result = answer_question(
            question,
            top_k=top_k,
            max_distance=max_distance,
            provider=DEFAULT_PROVIDER,
        )
        print_qa_result(result)
        log_retrieval_record(result)
        return

    print(f"Maintenance RAG Assistant ready (provider={DEFAULT_PROVIDER}). Type 'exit' to quit.")
    while True:
        q = input("\nAsk a maintenance question: ").strip()
        if not q:
            continue
        if q.lower() in ("exit", "quit"):
            break
        result = answer_question(
            q,
            top_k=top_k,
            max_distance=max_distance,
            provider=DEFAULT_PROVIDER,
        )
        print_qa_result(result)
        log_retrieval_record(result)


if __name__ == "__main__":
    import sys

    args = sys.argv[1:]
    reindex_flag = "--reindex" in args
    args = [a for a in args if a != "--reindex"]

    single_question = " ".join(args).strip() if args else None
    run_cli(question=single_question, reindex=reindex_flag)
