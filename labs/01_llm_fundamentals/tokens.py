"""See how the embedding model's tokenizer splits a sentence."""

import logging
import os
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)  # Hide library notices to keep output clean.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from utils.llm import model

DEMO = "Hello, world! Zyxqorp deployed v2.5.1 on 12/26/2026 🚀"

text = input("Sentence (Enter for demo): ").strip() or DEMO
encoded = model.tokenizer(text, return_special_tokens_mask=True, verbose=False)
ids = encoded["input_ids"]
tokens = model.tokenizer.convert_ids_to_tokens(ids)

print(f"\n{'ID':>6}  {'TOKEN':<12} KIND")
for token_id, token, is_special in zip(ids, tokens, encoded["special_tokens_mask"]):
    if is_special:
        kind = "special (added by the tokenizer)"
    elif token == model.tokenizer.unk_token:
        kind = "text it could not represent"
    elif token.startswith("##"):
        kind = "continues the previous token"
    else:
        kind = "text"
    print(f"{token_id:>6}  {token:<12} {kind}")

special = sum(encoded["special_tokens_mask"])
print(f"\nWords (split on spaces): {len(text.split())}")
print(f"Tokens: {len(ids)} ({len(ids) - special} from text + {special} special)")
