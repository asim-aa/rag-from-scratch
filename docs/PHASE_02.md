# Phase 2: Embeddings and Database Vectorization

## The big picture

```
                      all-MiniLM-L6-v2 (pretrained model, cached on disk)
                                     ▲
                                     │ loads once
                              src/utils/llm.py          text ──> list of 384 floats
                                     ▲
                                     │ from utils.llm import embed
                            src/database/vectorize_data.py
                              │              ▲
      UPDATE task_desc_vector │              │ SELECT id, task_desc
                              ▼              │
                          database/tasks.db (table: tasks)
```

Nothing searches the vectors yet. This phase only creates and stores them.

## Concepts

### Embeddings
- **Why:** "logging in" and "access their accounts" mean similar things but share
  no words. Matching letters (`LIKE`) cannot see that.
- **What:** a list of numbers representing the meaning of a piece of text. Texts
  with similar meaning get lists that are close to each other.
- **How here:** each `task_desc` gets one embedding.

### Embedding models
- **Why:** nobody can write those numbers by hand.
- **What:** a neural network already trained on many sentence pairs, so that
  related sentences receive nearby embeddings. We use it; we do not train it.
- **How here:** `all-MiniLM-L6-v2`, a small model that runs on your computer with
  no API key. It is downloaded from Hugging Face once, then read from a cache.

### Vectors and dimensions
- **Why:** computers need a fixed, numerical form to compare things.
- **What:** a vector is an ordered list of numbers. Its number of entries is its
  dimension.
- **How here:** this model always outputs **384** dimensions, for two words or
  two sentences. No single number has a readable meaning; the pattern across all
  of them does. This model also scales every vector to length 1. Input beyond 256
  tokens (word pieces) is silently cut off.

### Vectorization
- **Why:** embedding all stored text in advance means it is not redone for every
  future question.
- **What:** converting data into vectors and keeping them.
- **How here:** `database/vectorize_data.py` embeds all 10 descriptions. Only natural
  language is embedded. Names, statuses and dates are exact values, which SQL
  filters better (`WHERE status = 'pending'`).

### Python database connections
- **Why:** a program needs a channel to the database file.
- **What:** `sqlite3.connect(path)` returns a connection that runs SQL. Changes
  are grouped in a transaction and saved by `commit()`.
- **How here:** connect, update all rows, commit once, close. If something fails
  before `commit()`, no vectors are half-written. Values are passed with `?`
  placeholders (a parameterized query), so they are never read as SQL.

### Python imports and reusable modules
- **Why:** write embedding logic once and use it in many places.
- **What:** a `.py` file is a module. `import` runs it once per program and makes
  its names available.
- **How here:** `from utils.llm import embed`. The model line in `utils/llm.py` runs at
  that first import, so the model loads once however often you call `embed`.

### JSON serialization and deserialization
- **Why:** a SQLite column cannot hold a Python list.
- **What:** serialization turns an object into text (`json.dumps`);
  deserialization turns the text back (`json.loads`).
- **How here:** `[-0.046, -0.033, ...]` is stored as `TEXT` in `task_desc_vector`.

### Database schema migration
- **Why:** your existing database has data, so you cannot just recreate it.
- **What:** a change to the structure of a database that keeps its data.
- **How here:** `ALTER TABLE tasks ADD COLUMN task_desc_vector TEXT` adds an
  empty (`NULL`) column. It runs only if `PRAGMA table_info` shows the column is
  missing. New databases get the column from `schema.sql`.

### Virtual environments and dependencies
- **Why:** different projects need different library versions.
- **What:** a virtual environment is a private folder of installed packages. A
  dependency is a package your code needs.
- **How here:** `.venv/` (ignored by Git), recreated from `requirements.txt`.
  The three packages that affect the vectors are pinned. The packages *they*
  depend on are not, so two installs made months apart may differ slightly.

### Separation of concerns
- **Why:** code with one job is easier to read, test and reuse.
- **What:** each part of a program has one responsibility.
- **How here:**

| File | Knows about | Does not know about |
|---|---|---|
| `schema.sql` | table structure | Python, models |
| `utils/llm.py` | the model | databases |
| `database/vectorize_data.py` | the database | how embeddings are computed |

## Walkthrough: `src/utils/llm.py`

1. `from sentence_transformers import SentenceTransformer` imports the library.
2. `model = SentenceTransformer("all-MiniLM-L6-v2")` loads the model at import.
3. `embed(text)` calls `model.encode(text)`, which returns a NumPy array, and
   converts it with `.tolist()` into ordinary Python floats.
4. `generate(prompt, system)` calls Ollama. It belongs to Phase 3.

## Walkthrough: `src/database/vectorize_data.py`

1. `DATABASE_PATH` is built from the script's own location, so it works from any
   current directory.
2. `add_vector_column` migrates a Phase 1 database.
3. `vectorize_tasks` reads `(id, task_desc)` pairs, then for each one: `embed`,
   `json.dumps`, `UPDATE ... WHERE id = ?`.
4. `main` checks the file exists, connects, calls the two functions, commits,
   closes and prints a summary.
5. `if __name__ == "__main__":` runs `main()` only when the file is executed, not
   when it is imported.

To add another text field later, give it its own vector column and extend the
`SELECT` and `UPDATE`.

## How the files communicate

Running `python src/database/vectorize_data.py` starts a script that adds `src/` to Python's
import path, so `from utils.llm import embed` finds `utils/llm.py`. The pipeline passes a string in and
gets a list of floats back. That function call is their only connection, which is
why a later phase can reuse `embed` on a user's question. Questions and stored
tasks **must** use the same model, or their vectors cannot be compared.

## Commands

Run from the project root.

```bash
# One-time setup (Python 3.12; the download is large, mostly PyTorch)
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Only if database/tasks.db does not exist yet
sqlite3 -bail database/tasks.db < database/schema.sql
sqlite3 -bail database/tasks.db < database/sampledata.sql

# Try the embedding engine
PYTHONPATH=src python -c "from utils.llm import embed; v = embed('Hello'); print(len(v), v[:5])"

# Vectorize (safe to run repeatedly)
python src/database/vectorize_data.py

# Check the result: expect 10 rows of 384
sqlite3 -box database/tasks.db \
  "SELECT id, json_array_length(task_desc_vector) AS dims,
          substr(task_desc_vector, 1, 40) AS preview FROM tasks;"
```

A warning about "unauthenticated requests to the HF Hub" is harmless. To skip the
network check once the model is cached, prefix a command with `HF_HUB_OFFLINE=1`.

## Check your understanding

1. Why would `LIKE '%log%'` miss task 2, and why might an embedding not?
2. Why must a future user question be embedded with the same model?
3. Why do we embed `task_desc` but not `due_date` or `status`?
4. If you edit a task's description, what is wrong with its vector until you run
   the pipeline again?
5. What would be left in the database if the script crashed on task 6, before
   `commit()`?

## Hands-on exercises

1. **Dimensions.** In `PYTHONPATH=src python`, embed one word and then a long
   paragraph. Predict both lengths first. Then call `embed` twice on the same
   sentence and compare the results with `==`.
2. **Read a vector back.** In a new script of your own, select the vector for one
   task with a `?` placeholder, `json.loads` it, and print its type, length and
   first five values. What happens for an `id` that does not exist?
3. **Embed only what is missing.** Add `WHERE task_desc_vector IS NULL` to the
   `SELECT` in `vectorize_tasks`. Run it twice and explain the counts. Then change
   one description in a copy of the database and explain why this version is now
   wrong for that row. Undo with `git restore src/database/vectorize_data.py`.
