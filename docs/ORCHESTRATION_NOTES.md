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

`src/rag/chat.py` already orchestrates. The `user_chat` function runs these steps
in order and returns a 503 error if the database or stored embeddings fail.

```mermaid
flowchart LR
    Q["question"] --> R["retrieve_tasks<br/>embed, read, rank"] --> P["build_prompt"] --> G["chat"] --> A["answer"]
```

```python
tasks = retrieve_tasks(question)
system_prompt = INSTRUCTIONS + "\n\n" + build_prompt(question, tasks)
answer = chat(system_prompt, question)
```

## Three patterns

### Sequential: a fixed order

```mermaid
flowchart TD
    I["Input"] --> R["Step 1: Retrieval"] --> A["Step 2: Augmentation"] --> G["Step 3: Generation"] --> O["Output"]
    class I,O io
    class R,A,G work
    classDef io stroke:#94a3b8,stroke-width:2px
    classDef brain stroke:#8b3fd9,stroke-width:2px
    classDef work stroke:#3b63d6,stroke-width:2px
    classDef observe stroke:#c77c2e,stroke-width:2px
    classDef done stroke:#4a9e55,stroke-width:2px
```

Use it when each step needs the one before. Our RAG app works this way.

### Conditional: choose a path

```mermaid
flowchart TD
    U["User request"] --> C{"Needs database<br/>information?"}
    C -->|Yes| R["RAG pipeline"]
    C -->|No| D["Direct LLM response"]
    class U io
    class C brain
    class R work
    class D done
    classDef io stroke:#94a3b8,stroke-width:2px
    classDef brain stroke:#8b3fd9,stroke-width:2px
    classDef work stroke:#3b63d6,stroke-width:2px
    classDef observe stroke:#c77c2e,stroke-width:2px
    classDef done stroke:#4a9e55,stroke-width:2px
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
flowchart TD
    G["User goal"] --> L["<b>LLM decides next step</b><br/>Select a tool or finish"]
    L --> E["Execute selected tool"] --> O["Observe tool result"]
    O -->|Repeat if needed| L
    L -. When complete .-> F["Final response"]
    class G io
    class L brain
    class E work
    class O observe
    class F done
    classDef io stroke:#94a3b8,stroke-width:2px
    classDef brain stroke:#8b3fd9,stroke-width:2px
    classDef work stroke:#3b63d6,stroke-width:2px
    classDef observe stroke:#c77c2e,stroke-width:2px
    classDef done stroke:#4a9e55,stroke-width:2px
```

The model picks tools and decides whether to continue, within limits the
application sets. `src/agent/my_agent.py` and `src/mcp/my_mcp_client.py` work this way.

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

### Single-agent orchestration

One agent coordinates several tools. It decides which to use, when, and whether
more steps are needed.

```mermaid
flowchart TD
    U["User request"] --> A["<b>AI agent</b><br/>Decides and orchestrates"]
    A --> C["Calculator"]
    A --> S["SQL search"]
    A --> W["Web search"]
    class U io
    class A brain
    class C,S,W work
    classDef io stroke:#94a3b8,stroke-width:2px
    classDef brain stroke:#8b3fd9,stroke-width:2px
    classDef work stroke:#3b63d6,stroke-width:2px
    classDef observe stroke:#c77c2e,stroke-width:2px
    classDef done stroke:#4a9e55,stroke-width:2px
```

### Multi-agent orchestration

An orchestration agent, often called a **supervisor agent**, coordinates
specialized agents. Each can orchestrate its own tools, so orchestration happens
at several levels.

```mermaid
flowchart TD
    U["User request"] --> S["<b>Supervisor agent</b><br/>Delegates and coordinates"]
    S --> R["<b>Research agent</b><br/>Find information"]
    S --> A["<b>Analysis agent</b><br/>Analyze data"]
    S --> W["<b>Writing agent</b><br/>Prepare report"]
    R --> T1["Search tools"]
    A --> T2["Python / SQL"]
    W --> T3["Writing tools"]
    class U,T1,T2,T3 io
    class S brain
    class R,A,W work
    classDef io stroke:#94a3b8,stroke-width:2px
    classDef brain stroke:#8b3fd9,stroke-width:2px
    classDef work stroke:#3b63d6,stroke-width:2px
    classDef observe stroke:#c77c2e,stroke-width:2px
    classDef done stroke:#4a9e55,stroke-width:2px
```

> All agentic systems need orchestration, but not all orchestration needs agents.
> An orchestrator can be a plain Python function.

| Term | Meaning |
|---|---|
| Agent | An AI system that selects actions toward a goal |
| Orchestration agent | An agent that coordinates agents or components |
| Multi-agent system | Several agents working toward a goal |

## How we built it

[labs/03_orchestration](../labs/03_orchestration/README.md) has all three
patterns, using the app's own functions. A local Ollama model routes and picks tools; the
app's OpenAI models do the search and the `sequential` answer. The snippets
below are shortened from `orchestration.py`.

### Sequential: call the steps in order

```python
def sequential(question):
    records = build_prompt(question, retrieve_tasks(question))
    return answer_with(INSTRUCTIONS + "\n\n" + records, question)   # the app's chat()
```

### Conditional: ask the model, then branch

```python
route = chat([{"role": "user", "content":
    f"Is this about a team's work tasks? Reply only yes or no.\n\n{question}"}])["content"]
if route.strip().lower().startswith("yes"):
    return sequential(question)
return chat([{"role": "user", "content": question}])["content"]
```

### Agentic: loop until the model stops asking for tools

```python
for _ in range(max_steps):                 # never loop forever
    reply = chat(messages, TOOLS)          # model sees the tool descriptions
    messages.append(reply)                 # state: the conversation so far
    if not reply.get("tool_calls"):
        return reply["content"]            # done
    for call in reply["tool_calls"]:
        name, args = call["function"]["name"], call["function"]["arguments"]
        messages.append({"role": "tool", "tool_name": name,
                         "content": run_tool(name, args)})
return "Stopped: step limit reached."
```

### Hybrid: code checks the model's request

```python
def run_tool(name, args):
    if name == "search_tasks" and args.get("query"):
        ...  # run the search
    if name == "tasks_by_status" and args.get("status") in STATUSES:
        ...  # list matching tasks
    return "Error: unknown tool or invalid argument."
```

The error goes back to the model as the tool's result, so it can try again.

- **State** here is the `messages` list. Each round adds to it.
- **Errors:** bad tool calls are rejected and the loop is limited. A model or
  database failure still stops the lab script.

### Same question, different result

```bash
python labs/03_orchestration/orchestration.py "Who has blocked work?"
```

| Pattern | What happened when tested |
|---|---|
| Sequential | Found nobody: search did not retrieve the blocked task |
| Conditional | Same: it routed to the same search |
| Agentic | Called `tasks_by_status("blocked")` and found Hannah Kim |

The agentic version did better because it had a tool that fits the question, not
just because a model was in charge.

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
