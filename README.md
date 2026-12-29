# rag-from-scratch

A small RAG (retrieval-augmented generation) application, built step by step to
learn databases, backend development and AI engineering. Ask a question about a
list of tasks; it finds the most relevant ones and a local model answers from them.

## Architecture

```
schema.sql + sampledata.sql ──> tasks.db <── vectorize_data.py ──> utils/llm.py
                                   │                                  ▲
client ── POST /chat ──> rag/chat.py ── read records and vectors      │
                             │  embed the question ───────────────────┤
                             │  rank by cosine similarity, take top 4 │
                             └─ records + question ──> generate ──────┘ ──> Ollama
```

## Current scope and status

**Phase 1 (database foundation): complete.** A SQLite table of tasks with 10
sample records.

**Phase 2 (embeddings and vectorization): complete.** Each task description is
embedded locally with `all-MiniLM-L6-v2` and stored as JSON.

**Phase 3 (RAG API): complete.** `POST /chat` retrieves relevant tasks and
generates an answer with `granite4.2:3b` through Ollama. There is no frontend,
authentication or conversation memory. See the limitations in
[docs/PHASE_03.md](docs/PHASE_03.md#limitations-seen-in-testing).

## Directory structure

```
rag-from-scratch/
├── database/
│   ├── schema.sql
│   └── sampledata.sql
├── docs/
│   ├── PHASE_01.md
│   ├── PHASE_02.md
│   └── PHASE_03.md
├── labs/              standalone experiments, each with its own README
├── src/
│   ├── agent/
│   │   └── my_agent.py
│   ├── database/
│   │   └── vectorize_data.py
│   ├── mcp/
│   │   ├── my_mcp_client.py
│   │   └── my_mcp_server.py
│   ├── rag/
│   │   └── chat.py
│   └── utils/
│       └── llm.py
├── requirements.txt
├── README.md
└── .gitignore
```

## File responsibilities

| File | Responsibility |
|---|---|
| `database/schema.sql` | Defines the `tasks` table and its constraints |
| `database/sampledata.sql` | Inserts 10 fictional tasks |
| `src/utils/llm.py` | Model calls: embeddings and Ollama generation |
| `src/database/vectorize_data.py` | Adds the vector column if needed and fills it |
| `src/rag/chat.py` | REST API: retrieval, prompt and generation |
| `src/agent/my_agent.py` | LangChain tool-calling agent |
| `src/mcp/` | MCP server and client |
| `requirements.txt` | Pinned Python dependencies |
| `docs/PHASE_01.md` | Learning notes and practice for Phase 1 |
| `docs/PHASE_02.md` | Learning notes and practice for Phase 2 |
| `docs/PHASE_03.md` | Learning notes and practice for Phase 3 |
| `.gitignore` | Keeps generated and private files out of Git |

`database/tasks.db` is generated locally and not committed.

## Set up Python

Uses Python 3.12. Run from the project root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Generation needs [Ollama](https://ollama.com) running, with the model:

```bash
ollama list                  # is granite4.2:3b there?
ollama pull granite4.2:3b    # if not (2.2 GB)
```

## Initialize the database

```bash
rm -f database/tasks.db    # start fresh (deletes any local changes to the data)
sqlite3 -bail database/tasks.db < database/schema.sql
sqlite3 -bail database/tasks.db < database/sampledata.sql
python src/database/vectorize_data.py
```

To upgrade an existing Phase 1 database, run only the last command. The first run
downloads the model (about 90 MB).

## Run the server

```bash
source .venv/bin/activate
uvicorn rag.chat:app --app-dir src --port 8001
```

Then open <http://localhost:8001/docs>, or in another terminal:

```bash
curl -s -X POST http://localhost:8001/chat \
  -H 'Content-Type: application/json' \
  -d '{"question": "Which tasks involve authentication?"}' | python3 -m json.tool
```

## Inspect the database

```bash
sqlite3 database/tasks.db ".tables"                              # list tables
sqlite3 database/tasks.db ".schema tasks"                        # table definition
sqlite3 -box database/tasks.db "PRAGMA table_info(tasks);"       # column details
sqlite3 -box database/tasks.db "SELECT COUNT(*) FROM tasks;"     # expect 10
# Name the columns: SELECT * would print all 384 numbers per row.
sqlite3 -box database/tasks.db "SELECT id, task_desc, assigned_to, status, due_date FROM tasks ORDER BY id;"
sqlite3 -box database/tasks.db "SELECT id, json_array_length(task_desc_vector) AS dims FROM tasks;"
```
