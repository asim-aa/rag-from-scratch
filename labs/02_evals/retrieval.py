"""The eval database, and two ways of picking records from it."""

import re
import sqlite3
from pathlib import Path

import server
from vectorize_data import vectorize_tasks

from grading import mentions

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATABASE = HERE / "eval.db"
COLUMNS = "id, task_desc, assigned_to, status, due_date, created_date"


def build_eval_database():
    """Make a fresh database of sample + extra tasks. The app's own is untouched."""
    DATABASE.unlink(missing_ok=True)
    connection = sqlite3.connect(DATABASE)
    for script in (ROOT / "database/schema.sql", ROOT / "database/sampledata.sql", HERE / "extra_tasks.sql"):
        connection.executescript(script.read_text())
    vectorize_tasks(connection)
    connection.commit()
    connection.close()
    server.DATABASE_PATH = DATABASE


def query(sql, values=()):
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    rows = [dict(row) for row in connection.execute(sql, values)]
    connection.close()
    return rows


def find_filters(question):
    """Return SQL conditions for a person or status named in the question."""
    conditions, values = [], []
    for row in query("SELECT DISTINCT assigned_to FROM tasks"):
        name = row["assigned_to"]
        if mentions(question, (name, name.split()[0])):
            conditions.append("assigned_to = ?")
            values.append(name)
    # Only for list questions: "Confirm task X is pending" must still find X if it is not.
    if re.search(r"\b(which|what|list|show)\b.*\btasks?\b", question, re.I):
        for status in ("pending", "in_progress", "blocked", "completed"):
            if mentions(question, status.replace("_", " ")):
                conditions.append("status = ?")
                values.append(status)
    return conditions, values


def filtered_retrieve(question, top_k):
    """Use SQL for due-date, person and status questions; otherwise the app's search."""
    conditions, values = find_filters(question)
    where = f" WHERE {' AND '.join(conditions)}" if conditions else ""
    if mentions(question, "due") and mentions(question, ("first", "earliest", "last", "latest")):
        order = "DESC" if mentions(question, ("last", "latest")) else "ASC"
        return query(f"SELECT {COLUMNS} FROM tasks{where} ORDER BY due_date {order} LIMIT 1", values)
    if conditions:
        return query(f"SELECT {COLUMNS} FROM tasks{where}", values)
    return server.retrieve_tasks(question, top_k=top_k)
