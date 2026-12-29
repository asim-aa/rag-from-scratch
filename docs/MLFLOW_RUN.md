# Running the project with MLflow

What it all means is in [MLFLOW_CONCEPTS.md](MLFLOW_CONCEPTS.md).

```mermaid
flowchart LR
    T1["1. MLflow"] --> T2["2. RAG server"] --> T3["3. MCP server"] --> T4["4. Send requests"] --> D["5. Read traces"]
```

## Already running the project, just adding MLflow?

Your database and `src/.env` stay as they are. In the project folder:

```bash
git pull                          # gets the MLflow code
source .venv/bin/activate
pip install -r requirements.txt   # installs mlflow
```

If `git pull` reports a conflict or refuses because you changed files, stop and
sort that out first. Then restart any running apps and go to **Every time** below.

## First-time setup

Needs Git, Python 3.12, `sqlite3` and your own OpenAI API key. These steps were
tested on macOS.

```bash
git clone https://github.com/asim-aa/rag-from-scratch.git
cd rag-from-scratch
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a file `src/.env` containing your key. Git ignores it.

```
OPENAI_API_KEY=your-key
```

Then build the database, which Git does not include:

```bash
sqlite3 -bail database/tasks.db < database/schema.sql
sqlite3 -bail database/tasks.db < database/sampledata.sql
PYTHONPATH=src python src/database/vectorize_data.py
```

It should print `Vectorized 10 tasks in tasks.db`. You only do this once.

## Every time

Each terminal starts in the project folder with the environment active:

```bash
cd rag-from-scratch      # use the path where you cloned it
source .venv/bin/activate
```

Start MLflow first. An app started while it is off runs without tracing until you
restart the app.

## Terminal 1: MLflow

```bash
mlflow ui --host 127.0.0.1 --port 5000
```

Always start it from the project folder, so it finds the same saved data.

## Terminal 2: RAG server

```bash
PYTHONPATH=src python -m rag.chat
```

## Terminal 3: MCP server

```bash
python src/mcp/my_mcp_server.py
```

## Terminal 4: send requests

Agent:

```bash
python src/agent/my_agent.py
```

MCP client (needs terminal 3):

```bash
python src/mcp/my_mcp_client.py
```

RAG (needs terminal 2):

```bash
curl -X POST http://localhost:9010/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"Which tasks involve authentication?"}'
```

Evals, which also log scores:

```bash
python labs/02_evals/eval_rag.py
```

These requests call OpenAI, which costs money.

## Read the traces

Open <http://127.0.0.1:5000>. Do not use `localhost:5000`: on macOS, AirPlay
answers there.

1. Choose an experiment.
2. Open **Traces** and click one.
3. Expand the spans and click each to see its inputs, outputs and time.

| Experiment | After running | You should find |
|---|---|---|
| `RAG` | the `curl` request | `user_chat` with its steps |
| `My Agent` | the agent | Model and tool calls |
| `MCP` | the MCP client | Model and tool calls |
| `MCP Server` | the MCP client | `multiply`, `get_weather` |
| `RAG Evaluations` | the evals | A `Baseline` run with two accuracy metrics, and traces |

For the scores, open `RAG Evaluations`, then **Runs**. Menu names can differ
between MLflow versions.

## If something goes wrong

| You see | Fix |
|---|---|
| `MLflow is not running ...: tracing is off.` | Start terminal 1, then restart the app |
| `403` in the browser | Use `127.0.0.1`, not `localhost` |
| `address already in use` | It is already running; use it or stop it with `Ctrl+C` |
| `All connection attempts failed` from the MCP client | Start terminal 3 |
| `No module named 'utils'` | Use the `PYTHONPATH=src` command for the RAG server |
| `503 Database unavailable` | Build the database, as in first-time setup |
| `Missing credentials` | Create `src/.env` with your key |
| No new traces | Restart the app after changing its code |

Stop a server with `Ctrl+C`.
