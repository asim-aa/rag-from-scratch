"""Run every case with the app's search and with SQL filters, side by side."""

import argparse
import logging
import os
import sys
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import httpx

import server
from cases import CASES
from grading import answer_passes, retrieval_passes
from retrieval import build_eval_database, filtered_retrieve

METHODS = {"app": server.retrieve_tasks, "filtered": filtered_retrieve}
LABEL = {True: "pass", False: "FAIL", None: "--"}


def run_case(case, retrieve, top_k):
    start = time.perf_counter()
    tasks = retrieve(case["question"], top_k=top_k)
    try:
        answer = server.generate_answer(server.build_prompt(case["question"], tasks))
        correct = answer_passes(case, answer)
    except httpx.HTTPError as error:  # A slow or failed reply fails the case, not the run.
        answer, correct = f"(no reply: {error})", False
    return {
        "category": case["category"], "question": case["question"], "answer": answer,
        "found": retrieval_passes(case, tasks), "correct": correct,
        "seconds": time.perf_counter() - start,
    }


def score(results, key):
    graded = [r[key] for r in results if r[key] is not None]
    return f"{sum(graded)}/{len(graded)}" if graded else "--"


def report(results):
    print(f"\n{'':<15}{'RETRIEVAL':<20}ANSWERS")
    print(f"{'CATEGORY':<15}" + f"{'app':<8}{'filtered':<12}" * 2)
    categories = list(dict.fromkeys(case["category"] for case in CASES))
    for category in categories + ["TOTAL"]:
        row = f"{category:<15}"
        for key in ("found", "correct"):
            for method, width in (("app", 8), ("filtered", 12)):
                picked = [r for r in results[method] if category in ("TOTAL", r["category"])]
                row += f"{score(picked, key):<{width}}"
        print(row)
    for method, rows in results.items():
        print(f"Average seconds per case, {method}: {sum(r['seconds'] for r in rows) / len(rows):.1f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--top-k", type=int, default=server.TOP_K)
    parser.add_argument("--runs", type=int, default=1)
    args = parser.parse_args()
    build_eval_database()

    results = {method: [] for method in METHODS}
    for run in range(1, args.runs + 1):
        print(f"\n=== run {run}, top_k={args.top_k} ===  (retrieval/answer)")
        print(f"{'app':<11}{'filtered':<11}question")
        for case in CASES:
            cells = ""
            for method, retrieve in METHODS.items():
                result = run_case(case, retrieve, args.top_k)
                results[method].append(result)
                cell = f"{LABEL[result['found']]}/{LABEL[result['correct']]}"
                cells += f"{cell:<11}"
            print(cells + case["question"], flush=True)

    report(results)
    failures = [r for r in results["filtered"][: len(CASES)] if not r["correct"]]
    print("\nAnswers still failing with filters:")
    for r in failures:
        print(f"- {r['question']}\n    got: {' '.join(r['answer'].split())[:250]}")
    if args.runs > 1:
        for method, rows in results.items():
            seen = {}
            for r in rows:
                seen.setdefault(r["question"], set()).add(r["correct"])
            print(f"Cases that flipped between runs, {method}: {sum(len(s) > 1 for s in seen.values())}")


if __name__ == "__main__":
    main()
