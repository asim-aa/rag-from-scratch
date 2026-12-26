# rag-from-scratch

A small RAG (retrieval-augmented generation) application, built step by step to
learn databases, backend development and AI engineering.

## Current scope and status

**Phase 1 (database foundation): complete.** A SQLite table of tasks with 10
sample records.

**Phase 2 (embeddings and vectorization): complete.** Each task description is
embedded locally with `all-MiniLM-L6-v2` and stored as JSON. There is no search,
retrieval, server or generative model yet.

## Directory structure

```
rag-from-scratch/
├── database/
│   ├── schema.sql
│   └── sampledata.sql
├── docs/
│   ├── PHASE_01.md
│   └── PHASE_02.md
├── src/
│   ├── embeds.py
│   └── vectorize_data.py
├── requirements.txt
├── README.md
└── .gitignore
```

## File responsibilities

| File | Responsibility |
|---|---|
| `database/schema.sql` | Defines the `tasks` table and its constraints |
| `database/sampledata.sql` | Inserts 10 fictional tasks |
| `src/embeds.py` | Turns text into a 384-number embedding |
| `src/vectorize_data.py` | Adds the vector column if needed and fills it |
| `requirements.txt` | Pinned Python dependencies |
| `docs/PHASE_01.md` | Learning notes and practice for Phase 1 |
| `docs/PHASE_02.md` | Learning notes and practice for Phase 2 |
| `.gitignore` | Keeps generated and private files out of Git |

`database/tasks.db` is generated locally and not committed.

## Set up Python

Uses Python 3.12. Run from the project root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Initialize the database

```bash
rm -f database/tasks.db    # start fresh (deletes any local changes to the data)
sqlite3 -bail database/tasks.db < database/schema.sql
sqlite3 -bail database/tasks.db < database/sampledata.sql
python src/vectorize_data.py
```

To upgrade an existing Phase 1 database, run only the last command. The first run
downloads the model (about 90 MB).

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
