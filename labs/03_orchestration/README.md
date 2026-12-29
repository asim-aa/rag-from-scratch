# Module 3: orchestration

One script that coordinates the RAG app's functions in three ways. The concept is
explained in [docs/ORCHESTRATION_NOTES.md](../../docs/ORCHESTRATION_NOTES.md).

## Run

Needs the database from the main README and Ollama running. From the repository
root:

```bash
source .venv/bin/activate
python labs/03_orchestration/orchestration.py                       # demo
python labs/03_orchestration/orchestration.py "Who has blocked work?"  # your question, all three
```

The router and tool loop use Ollama. `sequential` and the search use the app's
OpenAI models, so `OPENAI_API_KEY` must be in `src/.env`. The app and database are
not changed.

## Try this comparison

Ask "Who has blocked work?". When tested, `sequential` and `conditional` found
nobody, because meaning search did not retrieve the blocked task. `agentic` called
`tasks_by_status("blocked")` and found Hannah Kim.

## What to read

| Function | Pattern | Who decides |
|---|---|---|
| `sequential` | retrieve → build prompt → generate | Code |
| `conditional` | route to RAG or to the model alone | Model picks, code runs it |
| `agentic` | loop: pick a tool, run it, repeat | Model |

Two safeguards make `agentic` hybrid:

- `run_tool` checks the tool name and arguments before running anything.
- `max_steps` stops the loop after 4 rounds.

The `route:` and `tool:` lines in the output show each decision.

## Limits

- The router and tool choice are model decisions and can be wrong.
- There are only two tools, both read-only.
- A model or database error stops the script.

## Exercises

1. Ask a question that the router gets wrong. Improve the router's prompt.
2. Add a `tasks_by_person` tool, including its check in `run_tool`.
3. Set `max_steps=1` and explain what happens.
