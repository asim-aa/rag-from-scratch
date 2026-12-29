-- schema.sql
-- Responsibility: define the structure of the database. It holds no data.

CREATE TABLE tasks (
    -- Unique identifier for each task. SQLite assigns the next number
    -- automatically if an INSERT leaves it out.
    id            INTEGER PRIMARY KEY,

    -- What needs to be done, in natural language. A later phase will
    -- search this text by meaning.
    task_desc     TEXT NOT NULL,

    -- Name of the person responsible.
    assigned_to   TEXT NOT NULL,

    -- Current state. CHECK rejects anything outside this list, so typos
    -- such as 'done' or 'Pending' never get stored.
    status        TEXT NOT NULL
                  CHECK (status IN ('pending', 'in_progress', 'blocked', 'completed')),

    -- SQLite has no date type, so dates are TEXT in ISO 8601 form
    -- (YYYY-MM-DD). This form sorts correctly as plain text.
    -- date(x) returns x unchanged only when x is a real date in that form.
    due_date      TEXT NOT NULL CHECK (due_date IS date(due_date)),
    created_date  TEXT NOT NULL CHECK (created_date IS date(created_date)),

    -- Embedding of task_desc as a JSON array of numbers. NULL until
    -- src/database/vectorize_data.py fills it in.
    task_desc_vector TEXT
);
