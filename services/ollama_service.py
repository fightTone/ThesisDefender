import requests
from config import OLLAMA_BASE_URL


def list_models():
    """Get available chat-capable models from Ollama."""
    resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=10)
    resp.raise_for_status()
    models = resp.json().get("models", [])

    # Filter out embedding models and non-chat models
    skip_keywords = ["embed", "flux", "image", "z-image"]
    chat_models = []
    for m in models:
        name = m["name"].lower()
        if any(kw in name for kw in skip_keywords):
            continue
        chat_models.append({"name": m["name"], "size": m.get("size")})

    return chat_models


def generate(model, prompt, system=None):
    """Generate a completion from Ollama using chat endpoint."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {"model": model, "messages": messages, "stream": False}
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat", json=payload, timeout=120
    )
    resp.raise_for_status()
    return resp.json().get("message", {}).get("content", "")


def embed(text, model=None):
    """Get embeddings from Ollama."""
    from config import EMBEDDING_MODEL

    payload = {"model": model or EMBEDDING_MODEL, "input": text}
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/embed", json=payload, timeout=30
    )
    resp.raise_for_status()
    return resp.json().get("embeddings", [[]])[0]
