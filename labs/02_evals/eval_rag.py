"""Run five test questions through the RAG app and grade retrieval and answers."""

import logging
import os
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from server import build_prompt, generate_answer, retrieve_tasks

# (question, task ids that must be retrieved, words the answer must contain)
CASES = [
    ("Who is working on the password reset bug?", {1}, ["Priya"]),
    ("What is the status of the restore test?", {5}, ["blocked"]),
    ("Who is writing the onboarding guide?", {6}, ["Tom"]),
    ("Which tasks are about slow performance?", {8, 9}, ["dashboard", "search"]),
    ("Which tasks involve signing in?", {1, 2, 3}, ["password", "accounts", "two-factor"]),
]

retrieval_passed = answer_passed = 0
for question, ids, words in CASES:
    tasks = retrieve_tasks(question)
    answer = generate_answer(build_prompt(question, tasks))
    found = ids <= {task["id"] for task in tasks}
    correct = all(word.lower() in answer.lower() for word in words)
    retrieval_passed += found
    answer_passed += correct
    print(f"retrieval {'PASS' if found else 'FAIL'} | answer {'PASS' if correct else 'FAIL'} | {question}")
    if not correct:
        print(f"    got: {answer}")

print(f"\nRetrieval: {retrieval_passed}/{len(CASES)}   Answers: {answer_passed}/{len(CASES)}")
