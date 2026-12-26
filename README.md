# rag-from-scratch

A small RAG (retrieval-augmented generation) application, built step by step to
learn databases, backend development and AI engineering.

## Current scope and status

**Phase 1 (database foundation): complete.** A single SQLite table of tasks with
10 sample records. There is no Python, embedding, retrieval or model code yet.

## Directory structure

```
rag-from-scratch/
├── database/
│   ├── schema.sql
│   └── sampledata.sql
├── docs/
│   └── PHASE_01.md
├── src/
│   └── .gitkeep
├── README.md
└── .gitignore
```

## File responsibilities

| File | Responsibility |
|---|---|
| `database/schema.sql` | Defines the `tasks` table and its constraints |
| `database/sampledata.sql` | Inserts 10 fictional tasks |
| `docs/PHASE_01.md` | Learning notes and practice for Phase 1 |
| `src/.gitkeep` | Keeps the empty `src/` folder in Git (reserved for 3 Python scripts) |
| `.gitignore` | Keeps generated and private files out of Git |

`database/tasks.db` is generated locally and not committed.

## Initialize the database

Run from the project root:

```bash
rm -f database/tasks.db    # start fresh (deletes any local changes to the data)
sqlite3 -bail database/tasks.db < database/schema.sql
sqlite3 -bail database/tasks.db < database/sampledata.sql
```

## Inspect the database

```bash
sqlite3 database/tasks.db ".tables"                              # list tables
sqlite3 database/tasks.db ".schema tasks"                        # table definition
sqlite3 -box database/tasks.db "PRAGMA table_info(tasks);"       # column details
sqlite3 -box database/tasks.db "SELECT COUNT(*) FROM tasks;"     # expect 10
sqlite3 -box database/tasks.db "SELECT * FROM tasks ORDER BY id;"
```
