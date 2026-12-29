# MLflow

> **MLflow is an open-source platform for tracking, tracing and evaluating machine
> learning and AI applications.**

Think of it as a lab notebook for your experiments.

**Status:** tracing is on for the RAG app, the agent, the MCP client and server,
and the evals also log their scores (`src/utils/mlflow_utils.py`). The top-k
experiment and `labs/04_mlflow/` are still a plan.

## What

A place to record what you tried, what happened and how long it took, with a web
page to compare the results.

| Term | Meaning | Here |
|---|---|---|
| Experiment | A group of related runs | Comparing `top_k` values |
| Run | One execution | The evals at `top_k = 4` |
| Parameter | A setting you chose | `top_k`, model name |
| Metric | A measured result | Pass rate, latency |
| Artifact | A saved file | The failed answers |
| Trace | The record of one request | One `/chat` question |
| Span | One step inside a trace | Embed, retrieve, generate |

## Why

Our eval script prints scores, and they are gone when the terminal closes. To
answer these we need a record:

- Did changing `top_k`, the prompt or the model help?
- Which questions started failing?
- Which step makes a request slow?
- What did the agent actually call?

```mermaid
flowchart LR
    subgraph without["Without MLflow"]
        A["run evals"] --> B["read terminal"] --> C["try to remember"]
    end
    subgraph with["With MLflow"]
        D["run evals"] --> E["record settings + scores"] --> F["compare runs"]
    end
```

Git tracks how the code changes. MLflow tracks how the results change.

## How it fits

MLflow watches the application. It does not control it.

```mermaid
flowchart LR
    Q["question"] --> R["retrieve"] --> P["build prompt"] --> G["chat model"] --> A["answer"]
    R -. span .-> M[("MLflow")]
    P -. span .-> M
    G -. span .-> M
    E["eval scores"] -. run .-> M
```

| Part of the project | What to record |
|---|---|
| `src/rag/chat.py` | Trace of each step, latency |
| `src/utils/llm.py` | Model calls and token usage |
| `src/agent/my_agent.py`, `src/mcp/my_mcp_client.py` | Which tools were called |
| `labs/02_evals/eval_rag.py` | Settings, pass rates, failures |
| `labs/03_orchestration/orchestration.py` | Accuracy, latency and calls per pattern |

## Three stages

### 1. Experiment tracking

**Question:** does retrieving more records help, and what does it cost in time?

```python
import mlflow

mlflow.set_experiment("rag-top-k")

for top_k in (1, 2, 4, 6):
    with mlflow.start_run():
        mlflow.log_param("top_k", top_k)
        recall, latency = measure(top_k)      # our own code, using the eval cases
        mlflow.log_metric("recall", recall)
        mlflow.log_metric("latency_s", latency)
```

Recall is the share of the expected tasks that were retrieved.

### 2. Tracing

**Question:** what happened inside this request?

```python
rag.embed = mlflow.trace(rag.embed)                    # wrap from the lab,
rag.retrieve_tasks = mlflow.trace(rag.retrieve_tasks)  # without editing chat.py
rag.chat = mlflow.trace(rag.chat)
```

The agent and MCP client use LangChain, which can be traced automatically:

```python
mlflow.langchain.autolog()
```

### 3. Evaluation tracking

**Question:** did my change make the answers better or worse?

Keep the existing cases and grading, and log their results:

```python
with mlflow.start_run():
    mlflow.log_params({"top_k": 4, "model": "gpt-4.1-mini"})
    mlflow.log_metric("pass_rate", passed / total)
    mlflow.log_text("\n".join(failures), "failures.txt")
```

## Proposed lab

```
labs/04_mlflow/
├── tracking.py      stage 1
├── tracing.py       stage 2
├── evaluation.py    stage 3
└── README.md
```

## Run it

Start the server first, from the project folder, and leave it running:

```bash
source .venv/bin/activate
mlflow server --host 127.0.0.1 --port 5000
```

Then run any app and open <http://127.0.0.1:5000>. Use `127.0.0.1`, not
`localhost`: on macOS, AirPlay answers on `localhost:5000`.

Each app has its own experiment: `RAG`, `My Agent`, `MCP`, `MCP Server` and
`RAG Evaluations`. If the server is not running, the apps print a note and work
without tracing.

## Before you build it

- Traces hold prompts and task records. Keep the data on your computer.
- Never log API keys.
- `.gitignore` keeps MLflow's data out of Git.
- Runs that call OpenAI cost money.

## Not needed yet

Model registry, deployment, cloud hosting and production monitoring. We do not
train our own models.

## Check yourself

1. What is the difference between a parameter and a metric?
2. What is the difference between a trace and a span?
3. Why is MLflow useful when we already have evals?
4. How does it differ from Git?
