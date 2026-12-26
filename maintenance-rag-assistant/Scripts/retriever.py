from vector_store import get_vector_store

DEFAULT_TOP_K = 3
DEFAULT_MAX_DISTANCE = 1.40


def retrieve_documents(query, top_k=DEFAULT_TOP_K, doc_type=None, max_distance=DEFAULT_MAX_DISTANCE, store=None):
    db = store or get_vector_store()

    search_filter = None
    if doc_type:
        search_filter = {"doc_type": doc_type}

    results = db.similarity_search_with_score(query, k=top_k, filter=search_filter)

    hits = []
    for doc, distance in results:
        dist_val = round(float(distance), 4)
        # Keep a simple similarity helper for readability alongside raw distance.
        similarity = round(max(0.0, 1.0 - dist_val), 4)

        if max_distance is not None and dist_val > max_distance:
            continue

        hits.append({
            "source_name": doc.metadata.get("source_name", "unknown"),
            "doc_type": doc.metadata.get("doc_type", "unknown"),
            "chunk_index": doc.metadata.get("chunk_index", -1),
            "distance": dist_val,
            "similarity": similarity,
            "text": doc.page_content,
        })

    return hits


def format_retrieval_results(hits):
    if not hits:
        return "No relevant chunks matched within the distance threshold."

    lines = []
    for i, h in enumerate(hits, start=1):
        lines.append(
            f"{i}. [{h['source_name']} | {h['doc_type']} | chunk #{h['chunk_index']} "
            f"| dist={h['distance']} | sim={h['similarity']}]\n   {h['text']}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    test_query = "Why is my conveyor belt vibrating?"
    print("Query:", test_query)

    print("\n--- Top-K Similarity Search ---")
    hits = retrieve_documents(test_query, top_k=3, max_distance=None)
    print(format_retrieval_results(hits))

    print("\n--- Metadata Filtered (troubleshooting_guide) ---")
    filtered = retrieve_documents(
        test_query,
        top_k=2,
        doc_type="troubleshooting_guide",
        max_distance=None,
    )
    print(format_retrieval_results(filtered))
