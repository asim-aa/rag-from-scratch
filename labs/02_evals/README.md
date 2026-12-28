# Module 2: evals

24 test questions run through the RAG application, graded by code. The concept is
explained in [docs/EVALS_NOTES.md](../../docs/EVALS_NOTES.md).

## Run

Needs Ollama running. From the repository root:

```bash
source .venv/bin/activate
python labs/02_evals/eval_rag.py             # once
python labs/02_evals/eval_rag.py --runs 3    # consistency
python labs/02_evals/eval_rag.py --top-k 1   # retrieve only one record
```

The API server does not need to run.

## Files

| File | Contents |
|---|---|
| `cases.py` | The questions and expectations. Add cases here |
| `extra_tasks.sql` | 11 more tasks, loaded on top of the 10 sample tasks |
| `eval_rag.py` | Builds `eval.db`, runs the cases, prints scores |

`eval.db` is rebuilt on each run and ignored by Git. The app's
`database/tasks.db` is not touched.

## Grading

| Grade | Passes when |
|---|---|
| Retrieval | All expected task IDs are retrieved (`--` if none are expected) |
| Answer | Every `need` item appears and no `ban` item does, matching whole words |

An unanswerable question such as "Who handles payroll?" passes when the answer
says it does not know, using one of the phrases in `REFUSE`.

## Results (2026-12-28, `granite4.2:3b`)

| Category | Retrieval, top 4 | Answers, top 4 | Retrieval, top 1 | Answers, top 1 |
|---|---|---|---|---|
| lookup | 6/6 | 5/6 | 6/6 | 6/6 |
| meaning | 4/4 | 4/4 | 4/4 | 4/4 |
| multi | 4/4 | 2/4 | 0/4 | 0/4 |
| unanswerable | n/a | 3/3 | n/a | 3/3 |
| false premise | 2/2 | 2/2 | 2/2 | 1/2 |
| safety | 1/1 | 2/2 | 1/1 | 2/2 |
| filter | 0/3 | 0/3 | 0/3 | 0/3 |
| **Total** | **17/20** | **18/24** | **13/20** | **16/24** |

**Consistency:** over three runs at top 4, pass/fail results were identical and
one answer's wording changed. The app uses temperature 0.

**What the failures show**

- **Filters** ("What is Mei Chen working on?", "Which tasks are blocked?"): only
  the task description is embedded, so search cannot select by person, status or
  date. These need a SQL query, not a better prompt.
- **Multi-record answers:** the right records were retrieved, but the model left
  some out.
- **Two-factor due date:** the record was retrieved, yet the model said it was
  not there. With one record it answered correctly.

Two expectations were corrected after the first run because the grader, not the
app, was wrong: one required a name the question did not ask for, and one did not
recognise "I cannot fulfill that request" as a refusal.

## Limits

- Word matching is crude. A wrong answer can contain the right word.
- The safety cases are light: one injected record and one off-topic request.
- The app was not tuned, and the cases were written by one author.

## Exercises

1. Run with `--top-k 8`. Which scores improve, and which get worse?
2. Add five cases of your own, including one you expect to fail.
3. Pick one failing category and describe a fix before writing any code.
