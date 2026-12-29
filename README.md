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
                             └─ records + question ──> generate ──────┘ ──> OpenAI
```

## Current scope and status

**Phase 1 (database foundation): complete.** A SQLite table of tasks with 10
sample records.

**Phase 2 (embeddings and vectorization): complete.** Each task description is
embedded with OpenAI `text-embedding-3-small` and stored as JSON.

**Phase 3 (RAG API): complete.** `POST /chat` retrieves relevant tasks and
generates an answer with OpenAI `gpt-4.1-mini`. The notes in `docs/PHASE_*.md`
describe the earlier local-model version. There is no frontend,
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
| `src/utils/llm.py` | Model calls: OpenAI embeddings and chat |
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

The app uses OpenAI for embeddings (`text-embedding-3-small`) and answers
(`gpt-4.1-mini`). Put your key in `src/.env`, which Git ignores:

```bash
OPENAI_API_KEY=your-key
```

Task text and questions are sent to OpenAI. The labs also use
[Ollama](https://ollama.com) with `granite4.2:3b`.

## Initialize the database

```bash
rm -f database/tasks.db    # start fresh (deletes any local changes to the data)
sqlite3 -bail database/tasks.db < database/schema.sql
sqlite3 -bail database/tasks.db < database/sampledata.sql
PYTHONPATH=src python src/database/vectorize_data.py
```

To upgrade or re-embed an existing database, run only the last command.

## Run the server

```bash
source .venv/bin/activate
cd src
python -m rag.chat        # port 9010
```

Then open <http://localhost:9010/docs>, or in another terminal:

```bash
curl -s -X POST http://localhost:9010/chat \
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
