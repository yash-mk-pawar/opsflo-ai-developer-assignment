from langchain_chroma import Chroma

from chunking import chunk_documents
from document_loader import load_maintenance_documents
from embeddings import get_embedding_model

PERSIST_DIRECTORY = "vector_db"
COLLECTION_NAME = "maintenance_documents"


def get_vector_store(embedding_model=None, persist_directory=PERSIST_DIRECTORY, collection_name=COLLECTION_NAME):
    emb = embedding_model or get_embedding_model()
    return Chroma(
        collection_name=collection_name,
        embedding_function=emb,
        persist_directory=persist_directory,
    )


def build_chunk_ids(chunks):
    ids = []
    for c in chunks:
        source_name = c.metadata.get("source_name", "unknown")
        idx = c.metadata.get("chunk_index", 0)
        ids.append(f"{source_name}::chunk_{idx}")
    return ids


def index_documents(chunks, embedding_model=None, reset=False):
    store = get_vector_store(embedding_model=embedding_model)

    if reset:
        existing = store.get()
        existing_ids = existing.get("ids", [])
        if existing_ids:
            store.delete(ids=existing_ids)

    ids = build_chunk_ids(chunks)
    if ids:
        # Remove matching IDs first so re-indexing stays clean without duplicate entries.
        store.delete(ids=ids)
        store.add_documents(documents=chunks, ids=ids)

    return len(ids)


def get_stored_count(store=None):
    db = store or get_vector_store()
    data = db.get()
    return len(data.get("ids", []))


if __name__ == "__main__":
    docs = load_maintenance_documents()
    chunks = chunk_documents(docs)
    added = index_documents(chunks, reset=True)
    total = get_stored_count()
    print(f"Indexed {added} chunks into {PERSIST_DIRECTORY} ({COLLECTION_NAME})")
    print(f"Total stored chunks in DB: {total}")
