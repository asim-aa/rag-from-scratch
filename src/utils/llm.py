"""Embedding engine: turns natural-language text into a vector."""

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI

from utils.mlflow_utils import trace

load_dotenv(override=True)

embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small")

gpt_model = ChatOpenAI(model="gpt-4.1-mini")


@trace  # MLflow span: the text sent and the vector returned.
def embed(text: str) -> list[float]:
    """Return the embedding of `text` as a list of 1536 floats."""
    return embeddings_model.embed_query(text)


@trace  # MLflow span: both prompts and the reply.
def chat(system_prompt: str, user_prompt: str) -> str:
    messages = [
        ("system", system_prompt),
        ("user", user_prompt),
    ]
    response = gpt_model.invoke(messages)
    return response.content
