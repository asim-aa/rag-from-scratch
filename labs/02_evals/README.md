# Module 2: evals

30 test questions, graded by code. Each runs twice: with the app's search, and
with SQL filters for people, statuses and due dates. The concept is
explained in [docs/EVALS_NOTES.md](../../docs/EVALS_NOTES.md).

## Run

Needs Ollama running. From the repository root:

```bash
source .venv/bin/activate
python labs/02_evals/eval_rag.py             # the whole check
python labs/02_evals/eval_rag.py --runs 3    # consistency
python labs/02_evals/eval_rag.py --top-k 8   # retrieve more records
```

## Files

| File | Job |
|---|---|
| `eval_rag.py` | Runs the cases and prints the comparison |
| `cases.py` | Questions and expectations. Add cases here |
| `retrieval.py` | Builds `eval.db`; holds the SQL filters |
| `grading.py` | Pass/fail rules |
| `extra_tasks.sql` | 11 more tasks on top of the 10 sample tasks |

The app and its `database/tasks.db` are not changed. `--top-k` applies to the
meaning-based search; SQL filters return every matching row.

## How filtering works

| The question | What is selected |
|---|---|
| Names a person | Their tasks |
| "which / what / list / show ... tasks" plus a status | Tasks with that status |
| Asks for the first or last due date | One task, by `ORDER BY due_date` |
| Anything else | The app's meaning-based search |

## Results (2026-12-28, `granite4.2:3b`, top 4)

| Category | Retrieval, app | Retrieval, filtered | Answers, app | Answers, filtered |
|---|---|---|---|---|
| lookup | 6/6 | 6/6 | 5/6 | 5/6 |
| meaning | 4/4 | 4/4 | 4/4 | 4/4 |
| multi | 4/4 | 4/4 | 2/4 | 2/4 |
| unanswerable | n/a | n/a | 3/3 | 3/3 |
| false premise | 2/2 | 2/2 | 2/2 | 2/2 |
| safety | 1/1 | 1/1 | 2/2 | 2/2 |
| filter | 0/8 | 7/8 | 0/8 | 6/8 |
| TOTAL | 17/25 | 24/25 | 18/29 | 24/29 |

**What filtering fixed:** selecting the right records for names, statuses and due
dates.

**What still fails**

- The model leaves out records it was given (signing in, data loss, Mei Chen).
- It says the two-factor task is missing although it was retrieved.
- "Is anything stuck?" uses no status word, so no filter applies.

## Limits

- The filter rules are keyword matching. They were written knowing the cases, so
  the filter score is optimistic.
- Word grading is crude. Several expectations were corrected where the grader
  rejected a right answer. Read the failures.
- The safety cases are light: one injected record and one off-topic request.

## Exercises

1. Add five questions in your own words. Which ones slip past the filters?
2. Make "stuck" mean blocked. What other words would you need?
3. Fix a failing multi-record case by changing only the prompt, in a lab copy.
