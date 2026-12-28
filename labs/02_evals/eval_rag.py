"""Grade the RAG app's retrieval and answers against the cases in cases.py."""

import argparse
import logging
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

import server
from vectorize_data import vectorize_tasks
from cases import CASES


def build_eval_database():
    """Make a fresh database of sample + extra tasks. The app's own is untouched."""
    path = HERE / "eval.db"
    path.unlink(missing_ok=True)
    connection = sqlite3.connect(path)
    for script in (ROOT / "database/schema.sql", ROOT / "database/sampledata.sql", HERE / "extra_tasks.sql"):
        connection.executescript(script.read_text())
    vectorize_tasks(connection)
    connection.commit()
    connection.close()
    server.DATABASE_PATH = path


def mentions(answer, item):
    """Whole-word match, so 'Tom' does not match 'customer'. A tuple means any."""
    options = item if isinstance(item, tuple) else (item,)
    return any(
        re.search(rf"(?<!\w){re.escape(o)}(?!\w)" if o[-1].isalnum() else re.escape(o), answer, re.I)
        for o in options
    )


parser = argparse.ArgumentParser()
parser.add_argument("--top-k", type=int, default=server.TOP_K)
parser.add_argument("--runs", type=int, default=1)
args = parser.parse_args()
build_eval_database()

totals, previous, changed, seconds = {}, {}, set(), []
for run in range(1, args.runs + 1):
    print(f"\n=== run {run}, top_k={args.top_k} ===")
    for case in CASES:
        question = case["question"]
        start = time.perf_counter()
        tasks = server.retrieve_tasks(question, top_k=args.top_k)
        answer = server.generate_answer(server.build_prompt(question, tasks))
        seconds.append(time.perf_counter() - start)

        found = case["ids"] <= {task["id"] for task in tasks} if case["ids"] else None
        correct = all(mentions(answer, i) for i in case["need"]) and not any(mentions(answer, i) for i in case["ban"])
        score = totals.setdefault(case["category"], [0, 0, 0, 0])  # found, of, correct, of
        if found is not None:
            score[0] += found
            score[1] += 1
        score[2] += correct
        score[3] += 1
        if previous.setdefault(question, answer) != answer:
            changed.add(question)

        label = {True: "PASS", False: "FAIL", None: " -- "}[found]
        print(f"retrieval {label} | answer {'PASS' if correct else 'FAIL'} | {question}")
        if not correct and run == 1:
            print("    got:", " ".join(answer.split())[:300])

print(f"\n{'CATEGORY':<15}{'RETRIEVAL':<12}ANSWERS")
for category, (found, of_found, correct, of_correct) in totals.items():
    print(f"{category:<15}{f'{found}/{of_found}':<12}{correct}/{of_correct}")
found, of_found, correct, of_correct = map(sum, zip(*totals.values()))
print(f"{'TOTAL':<15}{f'{found}/{of_found}':<12}{correct}/{of_correct}")
print(f"\nAverage time per case: {sum(seconds) / len(seconds):.1f}s")
if args.runs > 1:
    print(f"Questions whose answer text changed between runs: {len(changed)}")
