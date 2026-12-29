"""Embed a few sentences and compare their meanings."""

import logging
import os
import sys
from itertools import combinations
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import numpy as np

from utils.llm import embed

# Edit these, or pass your own sentences as command-line arguments.
SENTENCES = sys.argv[1:] or [
    "Fix the login system.",
    "Repair the authentication service.",
    "The weather is sunny today.",
]
if len(SENTENCES) < 2:
    sys.exit("Give at least two sentences to compare.")

vectors = [np.array(embed(sentence)) for sentence in SENTENCES]

for number, (sentence, vector) in enumerate(zip(SENTENCES, vectors), start=1):
    print(f"{number}. {sentence}")
    print(f"   dimensions: {len(vector)}, first five: {np.round(vector[:5], 4).tolist()}")

print("\nCosine similarity (higher = closer in meaning):")
scores = []
for i, j in combinations(range(len(SENTENCES)), 2):
    a, b = vectors[i], vectors[j]
    score = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
    scores.append((score, i + 1, j + 1))
    print(f"  {i + 1} vs {j + 1}: {score:.4f}")

score, first, second = max(scores)
print(f"\nMost similar: sentences {first} and {second} ({score:.4f})")
