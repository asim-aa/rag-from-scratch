# Module 2: evals

Five test questions run through the RAG application, graded by code. The concept
is explained in [docs/EVALS_NOTES.md](../../docs/EVALS_NOTES.md).

## Run

Needs the database from the main README and Ollama running. From the repository
root:

```bash
source .venv/bin/activate
python labs/02_evals/eval_rag.py
```

It calls the app's functions directly, so the API server does not need to run.

## How it works

Each case has a question, the task IDs that must be retrieved, and words the
answer must contain.

| Grade | Passes when |
|---|---|
| Retrieval | All expected IDs are among the retrieved tasks |
| Answer | All expected words appear in the answer (ignoring case) |

Grading them separately shows which half failed.

## First result (2026-12-28, `granite4.2:3b`)

Retrieval 5/5, answers 4/5. For "Which tasks involve signing in?" task 2 was
retrieved but left out of the answer.

## Limits

- Word matching is crude: a wrong answer can contain the right word, and a right
  answer can use a different one. Read the failures.
- Five cases run once say little about consistency.
- No unanswerable or hostile questions yet.

## Exercises

1. Add a question no task can answer, such as who handles payroll. How would you
   grade it?
2. Run the script three times. Do the results change?
3. In the script, call `retrieve_tasks(question, top_k=1)` and predict which
   scores will drop before running it.
