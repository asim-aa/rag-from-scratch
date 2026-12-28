# Orchestration

> **Orchestration is coordinating components, tools and models to complete a task.**

Think of a conductor: the musicians play, the conductor decides when and how they
play together.

## What

Managing **what** runs, **when**, in **what order**, and how **information flows**
between components. The orchestrator does not have to do the work itself.

## Why

A model alone cannot do everything. "Find the authentication tasks and tell me who
is responsible" needs several parts:

| Component | Job |
|---|---|
| Embedding model | Turn the question into a vector |
| Database | Hold the tasks |
| Similarity function | Pick the relevant ones |
| Generative model | Write the answer |
| **Orchestrator** | **Coordinate all of the above** |

It handles execution order, data flow, decisions, errors, state and efficiency.

## In our RAG app

`src/server.py` already orchestrates. The `chat` function runs these steps in
order and returns a 503 error if the database or Ollama fails.

```mermaid
flowchart LR
    Q["question"] --> R["retrieve_tasks<br/>embed, read, rank"] --> P["build_prompt"] --> G["generate_answer"] --> A["answer"]
```

```python
tasks = retrieve_tasks(question)
prompt = build_prompt(question, tasks)
answer = generate_answer(prompt)
```

## Three patterns

### Sequential: a fixed order

```mermaid
flowchart LR
    I["input"] --> A["retrieve"] --> B["augment"] --> C["generate"] --> O["output"]
```

Use it when each step needs the one before. Our RAG app works this way.

### Conditional: choose a path

```mermaid
flowchart LR
    Q["question"] --> C{"needs<br/>task data?"}
    C -->|yes| R["RAG"]
    C -->|no| G["model only"]
```

```python
if needs_retrieval(question):
    return rag(question)
return generate(question)
```

Choosing the path is called **routing**. In `labs/02_evals/eval_rag.py`,
`filtered_search` routes some questions to SQL and the rest to meaning search.

### Agentic: the model chooses the steps

```mermaid
flowchart LR
    Q["question"] --> M{"model:<br/>what next?"}
    M -->|use a tool| T["tool"] --> M
    M -->|done| A["answer"]
```

The model picks tools and decides whether to continue, within limits the
application sets. `src/my_agent.py` and `src/my_mcp_client.py` work this way.

| | Sequential | Conditional | Agentic |
|---|---|---|---|
| Path | Fixed | Branching | Dynamic |
| Decided by | Developer | Rules or model | Mostly the model |
| Complexity | Low | Medium | High |
| Predictability | High | Fairly high | Lower |

## Who decides?

The **pattern** and **who controls it** are separate choices.

| Pattern | Deterministic (code) | LLM-driven (model) |
|---|---|---|
| Sequential | Hardcoded steps | Model writes an ordered plan |
| Conditional | `if` / `else` | Model picks the route |
| Iterative | Loop with fixed rules | Agent decides whether to continue |

**Hybrid** orchestration mixes both. For example, the model picks a tool, and code
checks the arguments and whether the call is allowed.

## Agents and orchestration

An agent can orchestrate its own tools. An orchestration agent, often called a
**supervisor**, can coordinate other agents, which each use their own tools.

```mermaid
flowchart TD
    S["Supervisor agent"] --> A["Research agent"]
    S --> B["Database agent"]
    A --> T1["search tool"]
    B --> T2["SQL tool"]
```

> All agentic systems need orchestration, but not all orchestration needs agents.
> An orchestrator can be a plain Python function.

| Term | Meaning |
|---|---|
| Agent | An AI system that selects actions toward a goal |
| Orchestration agent | An agent that coordinates agents or components |
| Multi-agent system | Several agents working toward a goal |

## Do we need a framework?

No. Functions, conditions and loops are enough. Frameworks help as workflows grow.

| Tool | Use |
|---|---|
| Python | Coordinate by hand |
| LangChain | Compose LLM application parts |
| LangGraph | Stateful workflows with branches and loops |

Learn it by hand first, so you know what a framework automates.

## Where it fits

| Concept | Role |
|---|---|
| Tokens | The units models process |
| Context window | Limits how much a model can read |
| Embeddings | Represent meaning as numbers |
| RAG | Retrieves information to ground answers |
| **Orchestration** | **Coordinates the parts** |
| Evals | Measure whether the whole system works |

## Key terms

| Term | Meaning |
|---|---|
| Orchestrator | The logic that coordinates |
| Workflow | A sequence of operations |
| Routing | Selecting a path |
| State | Information about the current run |
| Deterministic | Controlled by predefined rules |
| Agentic | The model selects actions |

## Check yourself

1. What is orchestration, and why do we need it?
2. How does our RAG app already orchestrate?
3. How do sequential and conditional orchestration differ?
4. How do deterministic and LLM-driven orchestration differ?
5. What is hybrid orchestration?
6. Do we need LangChain or LangGraph?
