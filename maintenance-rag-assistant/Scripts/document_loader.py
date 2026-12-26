from langchain_core.documents import Document

DOC_FILES = [
    ("documents/maintenance_manual.txt", "maintenance_manual"),
    ("documents/machine_safety.txt", "safety_instructions"),
    ("documents/troubleshooting.txt", "troubleshooting_guide"),
]


def load_maintenance_documents(doc_files=DOC_FILES):
    docs = []

    for path, doc_type in doc_files:
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read().strip()
        except FileNotFoundError:
            print(f"Skipping missing file: {path}")
            continue

        if not text:
            continue

        file_name = path.split("/")[-1]
        docs.append(
            Document(
                page_content=text,
                metadata={
                    "source": path,
                    "source_name": file_name,
                    "doc_type": doc_type,
                    "source_path": path,
                },
            )
        )

    return docs


if __name__ == "__main__":
    documents = load_maintenance_documents()
    print(f"Loaded {len(documents)} documents")
    for d in documents:
        print("-", d.metadata["source_name"], "|", d.metadata["doc_type"], "|", len(d.page_content), "chars")
