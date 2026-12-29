# Agent notes (2026-12-26)

What we worked through, concept by concept: what it is, why it matters, how it
works and what we did.

```mermaid
flowchart LR
    A["1. Set up<br/>dependencies"] --> B["2. Tool-calling<br/>agent"]
    B --> C["3. Agent vs<br/>RAG"]
    C --> D["4. LLM<br/>fundamentals lab"]
```

## 1. Virtual environment

**What:** A folder (`.venv`) holding this project's own Python and packages.

**Why:** The shell's default Python here was micromamba's 3.9. The project uses
3.12, and installing into its own environment keeps other projects unaffected.

**How:**

```mermaid
flowchart LR
    R["requirements.txt"] -->|pip install| V[".venv<br/>Python 3.12.8"]
    V --> S["project scripts"]
    M["micromamba<br/>Python 3.9"] -. not used .- S
```

**What we did:** Installed `requirements.txt` into `.venv`, including `langchain`
1.7.1, `langchain-openai` 1.8.11 and `python-dotenv` 1.2.5. `pip check` reported
no broken requirements.

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Tool-calling agent

**What:** A language model in a loop with functions it may ask to have run.

**Why:** A model only produces text. Tools let it use exact calculations, live
data or other systems.

**How:** The model requests a tool call, your Python runs it, and the result goes
back to the model until it can answer.

```mermaid
sequenceDiagram
    participant U as You
    participant A as Agent (Python)
    participant M as gpt-4.1-mini
    participant T as Tools
    U->>A: Multiply 2 x 3, and weather in Dublin?
    A->>M: question + tool descriptions
    M-->>A: call multiply(2, 3) and get_weather("Dublin")
    A->>T: run the functions
    T-->>A: 6 and "68°F and sunny"
    A->>M: tool results
    M-->>A: final answer
    A-->>U: print it
```

This is the expected flow. The model decides what to call, so a real run can
differ.

**What we did:** Read and committed `src/agent/my_agent.py`. It has two tools:
`multiply`, and `get_weather`, a stub that returns the same weather for any city.
We did not run it; it needs an OpenAI API key in `.env`, which Git ignores.

## 3. Agent vs RAG

**What:** Two ways to build on a model. RAG follows a fixed path. An agent lets
the model choose its path.

**Why:** A fixed path is predictable and easy to test. A chosen path handles more
kinds of request.

**How:**

```mermaid
flowchart TB
    subgraph RAG["RAG (src/rag/chat.py)"]
        direction LR
        Q1["question"] --> E["embed"] --> S["top 4 tasks"] --> G["granite4.2:3b"] --> A1["answer"]
    end
    subgraph AG["Agent (src/agent/my_agent.py)"]
        direction LR
        Q2["question"] --> M{"model:<br/>need a tool?"}
        M -->|yes| T["run tool"] --> M
        M -->|no| A2["answer"]
    end
```

**What we did:** Compared the two and wrote the questions at the end.

## 4. LLM fundamentals lab

Three standalone experiments in
[labs/01_llm_fundamentals](../labs/01_llm_fundamentals/README.md), which has the
commands, exercises and code walkthroughs. They leave the RAG app unchanged.

```mermaid
flowchart LR
    X["text"] --> K["tokenizer"] --> I["token IDs"] --> N["MiniLM<br/>max 256 tokens"] --> V["384 numbers"]
    V --> C["cosine similarity"]
```

| Concept | What | Why | How we showed it | What we saw |
|---|---|---|---|---|
| Tokens | Words, word pieces and markers, each with an ID | Limits are counted in tokens | `tokens.py` prints each one | 8 words became 26 tokens |
| Input limit | The most a model can read | Extra text is silently lost here | `context_windows.py` adds text past the limit | The vector did not change |
| Embeddings | Numbers representing meaning | Finds related text with no shared words | `embeddings.py` compares three sentences | Login vs authentication: 0.70; vs weather: under 0.03 |

The embedding limit and a generative model's context window are different things:

```mermaid
flowchart TB
    subgraph E["all-MiniLM-L6-v2"]
        T1["one text, up to 256 tokens"] --> O1["a vector"]
    end
    subgraph G["granite4.2:3b in Ollama"]
        T2["instructions + prompt + answer<br/>share 4,096 tokens as loaded<br/>(model supports 131,072)"] --> O2["generated text"]
    end
```

## Five questions about the agent

1. **Who is really deciding?** The model chooses which tool to call, but Python
   runs it. In what sense is the agent acting, and where does responsibility sit
   if it picks the wrong tool or argument?

2. **Why would a model use a calculator for 2 × 3?** It can answer that unaided.
   What does "use tools whenever needed" mean when the model has to judge its own
   limits, and how would you test whether it judges them well?

3. **Can an agent tell when a tool is lying?** `get_weather` returns the same
   weather for any city. Should the model question implausible results, or is
   trusting its tools part of the design? What changes if a tool returns text
   written by a stranger?

4. **How much is the docstring part of the program?** The names, type hints and
   docstrings are what the model sees when choosing a tool. If rewording a
   sentence changes behavior, what does it mean to debug or version this code?

5. **When should this be an agent at all?** The RAG server follows a fixed path,
   while the agent lets the model choose. What do you gain in flexibility, what
   do you lose in predictability, and where would you draw the line?

To try question 3, make `get_weather` return something absurd, such as 500°F and
snowing, and see whether the final answer pushes back.
