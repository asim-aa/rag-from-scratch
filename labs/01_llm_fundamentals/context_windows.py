"""Compare the embedding model's input limit with Ollama's context window."""

import logging
import os
import readline  # noqa: F401  (lets input() accept lines over 1024 characters on macOS)
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import httpx
import numpy as np

from utils.llm import embed, model

OLLAMA = "http://localhost:11434/api"
NAME = "granite4.2:3b"
LONG = "Fix the login system. " * 60  # Deliberately over the embedding limit.

text = input("Text (Enter for a short demo): ").strip() or "Fix the login system."
count = len(model.tokenizer(text, verbose=False)["input_ids"])
limit = model.max_seq_length

print("\n--- Embedding model: all-MiniLM-L6-v2 ---")
print(f"Maximum input: {limit} tokens (including [CLS] and [SEP])")
print(f"Your text:     {count} tokens = {count / limit:.1%} of the budget")
print(f"Cut off:       {max(count - limit, 0)} tokens")

print("\n--- Going over the limit ---")
extra = "The weather is sunny today. "
print(f"Long text:     {len(model.tokenizer(LONG, verbose=False)['input_ids'])} tokens")
print("Sentence added at the END changes the vector?  ",
      not np.allclose(embed(LONG), embed(LONG + extra)))
print("Sentence added at the START changes the vector?",
      not np.allclose(embed(LONG), embed(extra + LONG)))

print(f"\n--- Generative model: {NAME} (Ollama) ---")
try:
    show = httpx.post(f"{OLLAMA}/show", json={"model": NAME}).raise_for_status().json()
    reply = httpx.post(f"{OLLAMA}/generate", timeout=120, json={
        "model": NAME, "prompt": text, "raw": True, "stream": False,
        "options": {"num_predict": 1},  # We only want the prompt's token count.
    }).raise_for_status().json()
    loaded = httpx.get(f"{OLLAMA}/ps").raise_for_status().json()["models"]
except httpx.HTTPError as error:
    sys.exit(f"Ollama not available: {error}")

maximum = next(v for k, v in show["model_info"].items() if k.endswith("context_length"))
window = next(m["context_length"] for m in loaded if m["name"] == NAME)
print(f"Model supports:        {maximum:,} tokens")
print(f"Loaded right now with: {window:,} tokens (prompt and answer share this)")
print(f"Your text, counted by Ollama: {reply['prompt_eval_count']} tokens")
