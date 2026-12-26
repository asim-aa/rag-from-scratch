"""Embedding engine: turns natural-language text into a vector."""

from sentence_transformers import SentenceTransformer

# Loaded once, when this module is first imported. Every later call reuses it.
# The first ever run downloads the model; after that it is read from a local cache.
model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(text: str) -> list[float]:
    """Return the embedding of `text` as a list of 384 floats."""
    # encode() returns a NumPy array; tolist() makes it plain Python (and JSON-ready).
    return model.encode(text).tolist()
