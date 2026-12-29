"""Embedding engine: turns natural-language text into a vector."""

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI

load_dotenv(override=True)

embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small")

gpt_model = ChatOpenAI(model="gpt-4.1-mini")


def embed(text: str) -> list[float]:
    """Return the embedding of `text` as a list of 384 floats."""
    # encode() returns a NumPy array; tolist() makes it plain Python (and JSON-ready).
    return embeddings_model.embed_query(text)


def chat(system_prompt: str, user_prompt: str) -> str:
    messages = [
        ("system", system_prompt),
        ("user", user_prompt),
    ]
    response = gpt_model.invoke(messages)
    return response.content
