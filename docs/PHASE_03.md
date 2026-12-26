# Phase 3: The Complete RAG Application

RAG (retrieval-augmented generation) means: **find** relevant records, **add**
them to the prompt, then let a model **write** an answer from them.

## Architecture

```
 Preparation (run once, and again whenever task text changes)

   schema.sql + sampledata.sql ──> tasks.db <── vectorize_data.py ──> embeds.py
                                                 (stores vectors)

 Each request

   curl / Swagger
        │  POST /chat {"question": "..."}
        ▼
   Uvicorn ──> FastAPI + Pydantic (server.py)      invalid body ──> 422
        │
        │ 1. embed(question) ───────────> embeds.py (all-MiniLM-L6-v2)
        │ 2. SELECT records + vectors <── tasks.db (read-only)
        │ 3. cosine similarity, sort, keep top 4             RETRIEVAL
        │ 4. instructions + records + question               AUGMENTATION
        │ 5. HTTP POST ─────────────────> Ollama (granite4.2:3b)   GENERATION
        ▼
   {"answer": "...", "retrieved_tasks": [...]}
```

## How the five core files work together

| File | Job | Used by |
|---|---|---|
| `database/schema.sql` | Defines the table | `sqlite3`, once |
| `database/sampledata.sql` | Adds 10 tasks | `sqlite3`, once |
| `src/embeds.py` | Text to vector | both Python files below |
| `src/vectorize_data.py` | Stores one vector per task | you, on the command line |
| `src/server.py` | Retrieves, builds the prompt, generates | Uvicorn |

The two Python programs never call each other. They share the database and
`embed()`. Using the same model on both sides is what makes the vectors comparable.

## Concepts

### Client-server architecture
- **Why:** many programs can use one service without containing its logic.
- **What:** a client asks; a server listens and replies.
- **How here:** curl or Swagger is the client, `server.py` the server.
  `server.py` is also a client of Ollama.

### REST APIs
- **Why:** a shared, predictable way for programs to talk over the web.
- **What:** an API is a program's interface for other programs. REST-style APIs
  use URLs, HTTP methods and usually JSON.
- **How here:** a very small one, with a single operation.

### HTTP requests and responses
- **Why:** client and server need an agreed message format.
- **What:** a request has a method, path, headers and body. A response has a
  status code, headers and body.
- **How here:** `200` success, `422` invalid request, `405` wrong method, `503`
  the database, embeddings or Ollama is unavailable.

### API endpoints
- **Why:** each operation needs its own address.
- **What:** a method plus a path.
- **How here:** `POST /chat`.

### FastAPI
- **Why:** parsing HTTP by hand is repetitive.
- **What:** a Python web framework that maps endpoints to functions and generates
  documentation.
- **How here:** `@app.post("/chat")`, and `/docs` for free.

### Uvicorn
- **Why:** FastAPI describes the app but does not listen on a network port.
- **What:** the server program that receives HTTP and calls the app.
- **How here:** `uvicorn server:app` means "the `app` object in `server.py`".

### Pydantic
- **Why:** never assume incoming data is correct.
- **What:** validates data against a class with type hints.
- **How here:** `ChatRequest` requires a non-blank string `question`.

### Dot products and vector norms
- **Why:** they are the two ingredients of cosine similarity.
- **What:** the dot product multiplies matching entries and adds them. A norm is
  a vector's length: the square root of its dot product with itself.
- **How here:** `np.dot` and `np.linalg.norm`.

### Cosine similarity
- **Why:** we need one number for "how alike are these two vectors?"
- **What:** `(a · b) / (|a| × |b|)`, the cosine of the angle between them.
  `1` same direction, `0` at right angles, `-1` opposite.
- **How here:** question vector against each task vector.
- **It is not a probability or a confidence percentage.** A score of 0.34 does
  not mean "34% relevant". Use it to order results for one question.

Example with `a = [1, 2]` and `b = [2, 1]`:

```
a · b = 1×2 + 2×1 = 4
|a|   = √(1² + 2²) = √5
|b|   = √(2² + 1²) = √5
similarity = 4 / (√5 × √5) = 4 / 5 = 0.8
```

`[1, 2]` and `[2, 4]` score 1.0: length is ignored, only direction counts.

### Semantic search
- **Why:** people rarely use the same words as the stored text.
- **What:** searching by meaning, using embeddings.
- **How here:** compare with keyword search on real records:

| Query | Result (task ids) |
|---|---|
| `LIKE '%locked out%'` | none |
| `LIKE '%profile%'` | none |
| Semantic: "Is anyone looking into people being locked out of their profiles?" | 2 (0.32), 1 (0.30), 3 (0.17), 8 (0.09) |

### Ranking and top-k retrieval
- **Why:** a prompt should hold the useful records, not everything.
- **What:** sort by score and keep the first `k`.
- **How here:** `TOP_K = 4`. There are always four results, even when none fit.

### Retrieval
- **Why:** the generative model knows nothing about your tasks.
- **What:** fetching the records relevant to a question.
- **How here:** `retrieve_tasks`, which compares all 10 stored vectors directly.
  No vector database is needed at this size.

### Augmentation
- **Why:** the model can only use what is in front of it.
- **What:** adding retrieved information to the prompt.
- **How here:** `build_prompt`.

### Generation
- **Why:** users want an answer, not a list of rows.
- **What:** a model writing text one token (word piece) at a time.
- **How here:** `generate_answer`, with `temperature` 0 for consistent wording.

### Prompt construction
- **Why:** wording and layout change how the model behaves.
- **What:** assembling instructions, context and question.
- **How here:** instructions go in Ollama's `system` field. Records (one JSON
  object per line) and the question go in `prompt`. Telling the model that
  records are data reduces prompt injection but cannot prevent it.

### Generative models versus embedding models

| | Embedding model | Generative model |
|---|---|---|
| Here | `all-MiniLM-L6-v2` | `granite4.2:3b` |
| Input → output | text → 384 numbers | text → text |
| Used for | finding records | writing the answer |
| Runs in | the Python process | Ollama |

### Ollama
- **Why:** run a generative model locally, with no API key or fees.
- **What:** a program that downloads and serves models over a local HTTP API.
- **How here:** `POST http://localhost:11434/api/generate`. In testing,
  `granite4.2:3b` declined an off-topic question that `qwen3:4b-instruct`
  answered from its own knowledge.

### RAG
- **Why:** answers about private, changing data without retraining a model.
- **What:** retrieval, augmentation, generation.
- **How here:** the `chat` function runs the three in order.

### Hallucinations and grounding
- **Why:** models can state false things fluently.
- **What:** a hallucination is unsupported output; grounding means tying the
  answer to supplied evidence.
- **How here:** grounding instructions, and the records are returned so you can
  check the answer against them. This lowers the risk; it does not remove it.

## Walkthrough of `src/server.py`

| Lines | What happens |
|---|---|
| 1 | Module docstring |
| 3–5 | Standard library: JSON, SQLite, file paths |
| 7–10 | HTTPX (call Ollama), NumPy (maths), FastAPI, Pydantic |
| 12 | Import `embed`; this also loads the embedding model at startup |
| 14 | Database path relative to this file |
| 16–20 | Ollama URL, model name, timeout |
| 22 | How many tasks to retrieve |
| 24–31 | Instructions for the generative model |
| 33 | Create the application |
| 36–42 | Request body: strip spaces, then require at least 1 character |
| 45–48 | `cosine_similarity`: convert both lists to NumPy arrays |
| 50–53 | Reject different dimensions, `NaN` and infinity |
| 55–59 | A zero vector scores 0 (avoids dividing by zero); otherwise the formula |
| 62–64 | `retrieve_tasks`: embed the question |
| 66–76 | Open read-only, select records and vectors, always close |
| 78–86 | For each row: remove the vector text, parse it, score the task |
| 88–89 | Sort highest first, keep the top `k` |
| 92–99 | `build_prompt`: records without their scores, then the question |
| 102–115 | `generate_answer`: POST to Ollama with a timeout |
| 116–117 | Raise on an HTTP error status; return the text |
| 120–122 | Register `POST /chat`; a plain `def` runs in a worker thread |
| 123–130 | Retrieve; turn database or embedding errors into `503` |
| 132–137 | Build the prompt and generate; turn Ollama errors into `503` |
| 139 | Return the answer and the evidence; FastAPI makes it JSON |

## Run and test it

From the project root, with the setup in the README done and Ollama running:

```bash
source .venv/bin/activate
ollama list                      # granite4.2:3b should be listed
uvicorn server:app --app-dir src --port 8001
```

Port 8001 is used because 8000 is often taken. Stop with `Ctrl+C`. Add
`--reload` to restart on code changes. In a second terminal:

```bash
curl -s -X POST http://localhost:8001/chat \
  -H 'Content-Type: application/json' \
  -d '{"question": "Which tasks involve authentication?"}' | python3 -m json.tool

curl -s -X POST http://localhost:8001/chat \
  -H 'Content-Type: application/json' \
  -d '{"question": "How are we helping new employees get up to speed?"}' | python3 -m json.tool

# Invalid: returns 422
curl -i -X POST http://localhost:8001/chat \
  -H 'Content-Type: application/json' -d '{"question": "   "}'
```

**Swagger:** open <http://localhost:8001/docs>, expand `POST /chat`, click **Try it
out**, edit the question, click **Execute**, and read the response body below.

## Limitations seen in testing

| Question | What happened | Why |
|---|---|---|
| How many tasks are completed? | "1". The database has 2 | Only 4 records reach the model. Counting needs SQL |
| Which screens feel slow? | Named only the search screen, although the dashboard task was retrieved | The model read the task too literally |
| What are we doing to avoid losing information? | Reports the backups, but downplays the blocked restore test | The small model judges relevance narrowly |
| What is the capital of France? | Declined, but 4 tasks were still returned | No minimum score |

**A trade-off we made.** With `TOP_K = 3` and a stricter instruction, the backup
task (ranked 4th) never reached the model, which answered "no information", and
it would not confirm that anyone was looking into locked-out users. Using
`TOP_K = 4` and asking it to report partly related records fixed both, but the
"slow screens" answer stopped mentioning the dashboard. These settings were tuned
on a handful of questions, so treat them as a starting point.

Also:
- **Stale embeddings:** editing `task_desc` does not update its vector. Run
  `python src/vectorize_data.py`. The server cannot detect this.
- **Metadata:** only `task_desc` is embedded, so "tasks assigned to Mei" or
  "due next week" does not filter by those columns. That needs SQL `WHERE`.
- **No current date** is given to the model, so it cannot judge "overdue".
- **Long questions** beyond 256 tokens are silently cut off by the embedding model.
- **Hallucinations** remain possible. Check answers against `retrieved_tasks`.
- **No memory or authentication:** each request stands alone. Keep it on localhost.

## Review questions

1. Which steps of a request are retrieval, augmentation and generation?
2. Why can the question not be embedded with a different model?
3. Why is a similarity of 0.34 not "34% confident"?
4. When the answer is wrong, how does `retrieved_tasks` tell you whether
   retrieval or generation failed?
5. Why does SQL answer "how many are completed?" better than RAG?
6. Why are vectors computed ahead of time for tasks but not for questions?

## Coding exercises

Undo any of these with `git restore src/server.py`.

1. **Cosine by hand.** Compute the similarity of `[3, 4]` and `[4, 3]` on paper,
   then check it with `cosine_similarity` (run `python` with `PYTHONPATH=src`).
2. **Change k.** Set `TOP_K = 10` and ask how many tasks are completed. Is it
   right now? Why would this not scale to 10,000 tasks?
3. **Minimum score.** Drop results below a threshold. Try 0.1, 0.2 and 0.3 and
   note which good results you lose. What should happen if nothing remains?
4. **See the prompt.** Print `prompt` inside `chat`, then ask a question and read
   exactly what the model received.
