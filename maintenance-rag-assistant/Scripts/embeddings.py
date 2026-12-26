from langchain_huggingface import HuggingFaceEmbeddings

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def read_env_value(key, default="", path=".env"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() == key:
                    return v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return default


def get_embedding_model(model_name=None):
    chosen_model = model_name or read_env_value("EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL)
    return HuggingFaceEmbeddings(
        model_name=chosen_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


if __name__ == "__main__":
    emb = get_embedding_model()
    vec_a = emb.embed_query("Machine is overheating")
    vec_b = emb.embed_query("Motor temperature is unusually high")
    print("Model:", emb.model_name)
    print("Vector length:", len(vec_a))
    print("Sample values (first 5):", [round(x, 4) for x in vec_a[:5]])

    # Cosine similarity for normalized vectors is just the dot product.
    sim = sum(a * b for a, b in zip(vec_a, vec_b))
    print("Similarity between sample queries:", round(sim, 4))
