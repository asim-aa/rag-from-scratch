# MLflow: what, why and how

> **MLflow is an open-source platform for tracking, tracing and evaluating machine
> learning and AI applications.**

Think of it as a lab notebook that writes itself while your code runs.

To run it, see [MLFLOW_RUN.md](MLFLOW_RUN.md).

## What

| Term | Meaning | In this project |
|---|---|---|
| Experiment | A group of related records | `RAG`, `My Agent` |
| Trace | The record of one request | One `/chat` question |
| Span | One step inside a trace | `embed`, `chat` |
| Run | One execution you want to compare | One eval pass |
| Parameter | A setting you chose | `top_k = 4` |
| Metric | A measured result | `accuracy` |
| Artifact | A saved file | Not used yet |
| Instrumentation | Code that captures this | `@trace`, `autolog()` |

```mermaid
flowchart TD
    E["Experiment: RAG"] --> T1["Trace: question 1"]
    E --> T2["Trace: question 2"]
    T1 --> S1["span"]
    T1 --> S2["span"]
    X["Experiment: RAG Evaluations"] --> R["Run: Baseline"]
    R --> P["parameters"]
    R --> M["metrics"]
```

## Why

Without it you see what the application answered. With it you also see how it got
there: what was retrieved, what the model was told, how long each step took and
what it cost.

```mermaid
flowchart LR
    Q["The answer is wrong or slow"] --> T["Open the trace"]
    T --> A{"Right records<br/>retrieved?"}
    A -->|no| R["Fix retrieval"]
    A -->|yes| B{"Answer uses them?"}
    B -->|no| G["Fix the prompt or model"]
    B -->|yes| S["Check the slowest span"]
```

Git tracks how the code changes. MLflow tracks how the application behaves.

## How it is built here

All setup lives in one file, `src/utils/mlflow_utils.py`. MLflow watches the
application; it does not control it.

```mermaid
flowchart TD
    C["rag/chat.py<br/>RAG"] --> U
    A["agent/my_agent.py<br/>Agent"] --> U
    M["mcp/my_mcp_client.py<br/>MCP"] --> U
    S["mcp/my_mcp_server.py<br/>MCP Server"] --> U
    E["labs/02_evals/eval_rag.py<br/>RAG Evaluations"] --> U
    U["<b>utils/mlflow_utils.py</b><br/>setup · trace · log_experiment"] --> D["MLflow server<br/>127.0.0.1:5000"]

    classDef app stroke:#3b63d6,stroke-width:2px
    classDef util stroke:#8b3fd9,stroke-width:2px
    classDef dash stroke:#4a9e55,stroke-width:2px
    class C,A,M,S,E app
    class U util
    class D dash
```

| Function | What it does |
|---|---|
| `setup_mlflow(name)` | Connects, picks the experiment, turns on tracing. If the server is off, the app runs without it |
| `@trace` | Records one function call as a span |
| `log_experiment(...)` | Saves a run's parameters and metrics |

### Two kinds of instrumentation

**Automatic:** `autolog()` records LangChain calls with no changes to your
functions. The agent and MCP client rely on it.

**Manual:** `@trace` on your own functions.

```python
@trace
def build_prompt(question, tasks):
    ...
```

Decorator order matters:

```python
@app.post("/chat")   # outermost: FastAPI registers the traced function
@trace
def user_chat(request):
```

## The RAG trace

```mermaid
flowchart TD
    U["user_chat"] --> R["retrieve_tasks"]
    U --> B["build_prompt"]
    U --> C["chat"]
    R --> E["embed"]
    C --> O["ChatOpenAI<br/>(from autolog)"]
```

### A real trace

One request, "Which tasks involve authentication?": 1.99 s, 421 tokens, about
$0.0002.

| Span | Time | What to inspect |
|---|---|---|
| `user_chat` | 1.99 s | Request and response |
| `retrieve_tasks` | 0.64 s | Records and similarity scores |
| `embed` | 0.63 s | Question and vector |
| `build_prompt` | 0.37 ms | Context given to the model |
| `chat` | 1.35 s | System prompt, question, reply |
| `ChatOpenAI` | 1.33 s | Model and token usage |

```mermaid
pie showData
    title Where the time went (seconds)
    "Generation" : 1.35
    "Retrieval" : 0.64
```

Generation dominates, and embedding is almost all of retrieval. This is one
request, not a benchmark.

### What it revealed

| Task | Similarity | In the answer? |
|---|---|---|
| 3: two-factor authentication | 0.4357 | Yes |
| 2: customers cannot access accounts | 0.3551 | **No** |
| 1: password reset login bug | 0.3248 | Yes |
| 4: database backups | 0.2332 | No |

Task 2 was retrieved and scored above task 1, yet the model left it out. So search
did its job and generation made the choice. Whether that is wrong depends on
whether you count task 2 as authentication.

## The agent and MCP traces

```mermaid
sequenceDiagram
    participant A as Client (experiment MCP)
    participant M as Model
    participant S as Server (experiment MCP Server)
    A->>M: question
    M-->>A: call multiply and get_weather
    A->>S: run the tools
    S-->>A: results
    A->>M: results
    M-->>A: final answer
```

| Experiment | Span names you will see |
|---|---|
| `My Agent`, `MCP` | `LangGraph`, `model`, `ChatOpenAI`, `tools`, `multiply`, `get_weather` |
| `MCP Server` | `multiply` or `get_weather`, one trace per call |

The client and server are separate processes, so their traces are not joined.

## Evaluation tracking

The eval script keeps its own cases and grading, then saves the scores:

```python
log_experiment(
    run_name="Baseline",
    params={"top_k": rag.TOP_K},
    metrics={"accuracy": ..., "filtered_accuracy": ...},
)
```

Run it again after a change and compare the two rows. Scores can move a little
between runs even with no change.

## Limits

- Traces contain prompts, task records and replies. Keep the server local.
- Never log API keys.
- Token cost figures are MLflow's estimates.
- Not used: artifacts, model registry, deployment and production monitoring.

## Check yourself

1. What is the difference between a trace and a span?
2. When do you need `@trace` if `autolog()` is on?
3. How does a trace tell you whether retrieval or generation failed?
4. What is the difference between a parameter and a metric?
5. Why are the MCP client and server traces separate?
