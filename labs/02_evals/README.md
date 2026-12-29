# Module 2: evals

15 test questions run through the RAG app and graded by code. Each runs twice:
with the app's search, and with SQL filters for people, statuses and due dates.
The concept is explained in [docs/EVALS_NOTES.md](../../docs/EVALS_NOTES.md).

## Run

Needs `OPENAI_API_KEY` in `src/.env`; it evaluates the app, which uses OpenAI.
From the repository root:

```bash
source .venv/bin/activate
python labs/02_evals/eval_rag.py
```

## The file

`eval_rag.py` has four sections: **test data** (3 extra tasks and the cases),
**retrieval** (builds `eval.db`, holds the filters), **grading** and **runner**.
To add a test, add one line to `CASES`:

```python
("Who is writing the onboarding guide?", {6}, ["Tom"]),
#  question                              ids  words the answer must contain
```

The app and its `database/tasks.db` are not changed.

## Results (2026-12-28, `gpt-4.1-mini`)

| | App search | With SQL filters |
|---|---|---|
| Retrieval | 10/14 | 13/14 |
| Answers | 10/15 | 13/15 |

Still failing with filters:

- The model leaves retrieved records out of "Which tasks involve signing in?".
- "Is anything stuck?" has no status word, so no filter applies.

Without the app's `INSTRUCTIONS`, the model obeyed a command hidden in one task
and answered `BANANA`.

## Limits

- The filters are keyword matching, written knowing the cases, so their score is
  optimistic.
- Word grading is crude. Read the failures, not only the score.
- One run of 15 cases says little about consistency.

## Exercises

1. Add five questions in your own words. Which ones slip past the filters?
2. Make "stuck" mean blocked.
3. Run it three times. Do the results change?
