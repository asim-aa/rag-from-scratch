# Phase 1: Database Foundation

## The big picture

```
 schema.sql ───────┐  (structure)
                   ├──> sqlite3 (command-line program) ──> database/tasks.db
 sampledata.sql ───┘  (data)                                └── table: tasks
                                     ▲                            ├── columns
                        your queries ┘                            └── 10 records
```

The `.sql` files are the **recipe** and are stored in Git. `tasks.db` is the
**result** and can be rebuilt at any time.

## Concepts

### Data
- **Why:** an application needs facts to work with.
- **What:** recorded information, such as a name, a date or a sentence.
- **How here:** each task's description, owner, status and dates.

### Database
- **Why:** loose notes are hard to search, check and update reliably.
- **What:** an organized collection of data, managed by software.
- **How here:** `tasks.db` holds our tasks.

### SQLite
- **Why:** we want a real database without installing or running a server.
- **What:** a small database engine that stores a whole database in one file.
- **How here:** the `sqlite3` command reads and writes `database/tasks.db`.

### SQL
- **Why:** we need a standard way to tell a database what we want.
- **What:** Structured Query Language. You describe the result you want, and the
  database works out how to get it.
- **How here:** both `.sql` files are SQL.

### Database schema
- **Why:** data is only dependable if everyone agrees on its shape.
- **What:** the definition of tables, columns, types and rules.
- **How here:** `schema.sql`. View it with `.schema`.

### Tables
- **Why:** similar things belong together.
- **What:** a named grid of rows and columns.
- **How here:** one table, `tasks`.

### Columns
- **Why:** every record needs the same kinds of information.
- **What:** a named field with a declared type.
- **How here:**

| Column | Purpose |
|---|---|
| `id` | Identifies one task |
| `task_desc` | What needs doing |
| `assigned_to` | Who is responsible |
| `status` | `pending`, `in_progress`, `blocked` or `completed` |
| `due_date` | When it should be finished |
| `created_date` | When it was recorded |

### Records
- **Why:** each real-world thing needs its own entry.
- **What:** one row in a table.
- **How here:** 10 rows, one per task.

### Data types
- **Why:** numbers and text are stored and compared differently.
- **What:** the kind of value a column is meant to hold.
- **How here:** `INTEGER` for `id`, `TEXT` for everything else. SQLite is
  flexible: a type is a preference ("type affinity"), so it will store text in
  most non-matching columns (`id` is an exception). It has no date type, so we
  store ISO 8601 text (`2027-01-08`), which sorts in date order.

### Primary keys
- **Why:** two tasks could have the same text, so we need a sure way to point at one.
- **What:** a column whose value is unique for every row.
- **How here:** `id INTEGER PRIMARY KEY`. If you omit `id` in an INSERT, SQLite
  picks the next number.

### Constraints
- **Why:** it is better to reject bad data than to clean it up later.
- **What:** rules the database enforces on every write.
- **How here:**
  - `PRIMARY KEY`: no two rows share an `id`.
  - `NOT NULL`: a value is required. `NULL` means "no value", which is not the
    same as an empty string `''`.
  - `CHECK (status IN (...))`: only the four listed statuses.
  - `CHECK (due_date IS date(due_date))`: `date()` turns a value into a clean
    `YYYY-MM-DD` date. If the result differs from what you typed
    (`01/05/2027`, `2027-02-30`), the row is rejected.

### INSERT
- **Why:** a new table is empty.
- **What:** adds rows.
- **How here:** `sampledata.sql` names each column, then lists 10 rows of values
  in that order.

### SELECT
- **Why:** stored data is useful only if you can get it back.
- **What:** reads rows without changing them. `WHERE` filters, `ORDER BY` sorts.
- **How here:** `SELECT * FROM tasks WHERE status = 'pending';`

### UPDATE
- **Why:** facts change.
- **What:** changes existing rows.
- **How here:** `UPDATE tasks SET status = 'completed' WHERE id = 1;`
  Without `WHERE`, **every** row is changed.

### Database persistence
- **Why:** data should survive after a program exits.
- **What:** data saved to disk, not only held in memory.
- **How here:** close `sqlite3`, open it again, and your rows are still in
  `tasks.db`. A `:memory:` database disappears on exit.

## The two SQL files

- **`schema.sql`** has one `CREATE TABLE` statement. It defines structure only.
- **`sampledata.sql`** has one `INSERT` statement. It adds data only. Its opening
  comment lists groups of tasks with similar meaning, for later experiments.

Keeping them separate means you can rebuild an empty database, or load different
data into the same structure.

## From empty to populated

1. `sqlite3 database/tasks.db` opens the file, creating it on the first write.
2. `< database/schema.sql` feeds in `CREATE TABLE`. The table exists with 0 rows.
3. `< database/sampledata.sql` feeds in `INSERT`. SQLite checks every row against
   the constraints. All 10 are saved, or none are if one is invalid, because a
   single statement succeeds or fails as a whole.
4. `SELECT` reads the rows back to confirm.

## Essential terminal commands

| Command | What it does |
|---|---|
| `cd ~/Desktop/rag-from-scratch` | Go to the project root |
| `ls -a` | List files, including hidden ones |
| `sqlite3 database/tasks.db` | Open an interactive SQL prompt |
| `-bail` | Stop at the first error |
| `< file.sql` | Send a file's contents to a command |

Inside the `sqlite3` prompt, commands starting with a dot belong to the program,
not to SQL: `.tables`, `.schema tasks`, `.mode box`, `.quit`. SQL statements end
with `;`.

## Hands-on practice

Work on a copy so `tasks.db` stays unchanged:

```bash
cp database/tasks.db database/practice.db
sqlite3 -box database/practice.db
```

Try these one at a time, and predict each result before you press Enter.

```sql
-- 1. Read two columns
SELECT id, task_desc FROM tasks;

-- 2. Filter and sort
SELECT task_desc, due_date FROM tasks
WHERE status = 'pending'
ORDER BY due_date;

-- 3. Group and count
SELECT status, COUNT(*) FROM tasks GROUP BY status;

-- 4. Match words. Which related sign-in tasks does this miss?
SELECT id, task_desc FROM tasks WHERE task_desc LIKE '%log%';

-- 5. Change one row, then check it
UPDATE tasks SET status = 'completed' WHERE id = 1;
SELECT id, status FROM tasks WHERE id = 1;

-- 6. Break a rule on purpose and read the error
UPDATE tasks SET status = 'done' WHERE id = 2;
```

Type `.quit`, then delete the copy with `rm database/practice.db`.

Exercise 4 shows the limitation that later phases address: matching letters is
not the same as matching meaning.

## Check your understanding

Answer in your own words before looking anything up.

1. Why do we commit the `.sql` files to Git but not `tasks.db`?
2. What goes wrong if dates are stored as `MM/DD/YYYY` text and you sort by them?
3. What is the difference between a schema and the data in it?
4. What happens if you run `sampledata.sql` a second time on the same database, and why?
5. Why is `assigned_to = 'Priya Sharma'` a weaker way to identify one task than `id = 1`?
