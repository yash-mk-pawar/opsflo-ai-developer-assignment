from langchain_text_splitters import RecursiveCharacterTextSplitter

from document_loader import load_maintenance_documents

DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 50


def chunk_documents(documents, chunk_size=DEFAULT_CHUNK_SIZE, chunk_overlap=DEFAULT_CHUNK_OVERLAP):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    # Track per-source chunk positions so logs and citations stay easy to trace.
    counters = {}
    for chunk in chunks:
        source_name = chunk.metadata.get("source_name", "unknown")
        idx = counters.get(source_name, 0)
        chunk.metadata["chunk_index"] = idx
        chunk.metadata["chunk_size_cfg"] = chunk_size
        chunk.metadata["chunk_overlap_cfg"] = chunk_overlap
        counters[source_name] = idx + 1

    return chunks


if __name__ == "__main__":
    docs = load_maintenance_documents()
    chunks = chunk_documents(docs)
    print(f"Created {len(chunks)} chunks from {len(docs)} documents")
    for c in chunks:
        print(
            "-",
            c.metadata.get("source_name"),
            f"# {c.metadata.get('chunk_index')}",
            "|",
            len(c.page_content),
            "chars",
        )
