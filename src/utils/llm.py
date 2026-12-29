"""Model calls: embed text (sentence-transformers) and generate text (Ollama)."""

import httpx
from sentence_transformers import SentenceTransformer

# The generative model writes answers. It is separate from the embedding model
# below, which only turns text into vectors.
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "granite4.2:3b"
OLLAMA_TIMEOUT_SECONDS = 120

# Loaded once, when this module is first imported. Every later call reuses it.
# The first ever run downloads the model; after that it is read from a local cache.
model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(text: str) -> list[float]:
    """Return the embedding of `text` as a list of 384 floats."""
    # encode() returns a NumPy array; tolist() makes it plain Python (and JSON-ready).
    return model.encode(text).tolist()


def generate(prompt: str, system: str) -> str:
    """Ask the local Ollama model to answer the prompt, following `system`."""
    response = httpx.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "system": system,
            "prompt": prompt,
            "stream": False,  # One complete reply instead of word-by-word pieces.
            "think": False,  # No hidden reasoning step: faster.
            "options": {"temperature": 0},  # Favour the most likely, factual wording.
        },
        timeout=OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["response"].strip()
