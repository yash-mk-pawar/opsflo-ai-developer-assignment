import json
import urllib.error
import urllib.request

from embeddings import read_env_value
from retriever import DEFAULT_MAX_DISTANCE, DEFAULT_TOP_K, retrieve_documents

DEFAULT_PROVIDER = "ollama"
DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "llama3.2"

REFUSAL_MESSAGE = "Sufficient information is not available in the provided maintenance documents."

PROMPT_TEMPLATE = (
    "You are an industrial maintenance assistant.\n\n"
    "Answer the question using only the provided context.\n"
    "Cite the source file name in parentheses when stating a fact.\n"
    "If the answer is not available in the context, "
    "state that sufficient information is not available.\n\n"
    "Context:\n{context}\n\n"
    "Question:\n{question}"
)


def build_context(hits):
    parts = []
    for h in hits:
        header = f"[{h['source_name']} | chunk #{h['chunk_index']}]"
        parts.append(f"{header}\n{h['text']}")
    return "\n\n".join(parts)


def call_ollama(prompt, model, base_url):
    url = base_url.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "stream": False,
        "options": {"temperature": 0},
        "messages": [
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Could not reach Ollama at {base_url}. Start Ollama (`ollama serve`) and verify `{model}` is pulled."
        ) from exc
    return data.get("message", {}).get("content", "").strip()


def generate_answer(question, hits, provider=None):
    if not hits:
        return REFUSAL_MESSAGE

    context = build_context(hits)
    prompt = PROMPT_TEMPLATE.format(context=context, question=question)

    model = read_env_value("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
    base_url = read_env_value("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
    return call_ollama(prompt, model, base_url)


def answer_question(question, top_k=DEFAULT_TOP_K, max_distance=DEFAULT_MAX_DISTANCE, doc_type=None, provider=None):
    hits = retrieve_documents(
        question,
        top_k=top_k,
        doc_type=doc_type,
        max_distance=max_distance,
    )
    answer = generate_answer(question, hits, provider="ollama")
    return {
        "question": question,
        "provider": "ollama",
        "answer": answer,
        "hits": hits,
    }


if __name__ == "__main__":
    sample_questions = [
        "What should I do if the conveyor belt starts vibrating?",
        "How do I calibrate a hydraulic press pressure gauge?",
    ]
    for q in sample_questions:
        res = answer_question(q, max_distance=1.40)
        print("\nQ:", res["question"])
        print("Provider:", res["provider"])
        print("Retrieved chunks:", len(res["hits"]))
        print("A:", res["answer"])
