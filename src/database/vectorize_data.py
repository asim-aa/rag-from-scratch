"""Vectorization pipeline: embed each task description and store it in SQLite."""

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/

from utils.llm import embed

# Built from this file's location, so the script works from any directory.
DATABASE_PATH = Path(__file__).resolve().parents[2] / "database" / "tasks.db"


def add_vector_column(connection: sqlite3.Connection) -> None:
    """Add task_desc_vector to a database created before Phase 2."""
    columns = [row[1] for row in connection.execute("PRAGMA table_info(tasks)")]
    if "task_desc_vector" not in columns:
        connection.execute("ALTER TABLE tasks ADD COLUMN task_desc_vector TEXT")


def vectorize_tasks(connection: sqlite3.Connection) -> int:
    """Embed every task description and return the number of rows updated."""
    tasks = connection.execute("SELECT id, task_desc FROM tasks").fetchall()

    for task_id, task_desc in tasks:
        vector_json = json.dumps(embed(task_desc))
        # UPDATE changes the existing row, so re-running never adds records.
        connection.execute(
            "UPDATE tasks SET task_desc_vector = ? WHERE id = ?",
            (vector_json, task_id),
        )

    return len(tasks)


def main() -> None:
    # sqlite3.connect() would silently create an empty file, so check first.
    if not DATABASE_PATH.exists():
        sys.exit(f"Database not found: {DATABASE_PATH} (see README to create it)")

    connection = sqlite3.connect(DATABASE_PATH)
    try:
        add_vector_column(connection)
        updated_count = vectorize_tasks(connection)
        # Nothing is saved until commit: a failure part-way leaves no partial update.
        connection.commit()
    finally:
        connection.close()

    print(f"Vectorized {updated_count} tasks in {DATABASE_PATH.name}")


if __name__ == "__main__":
    main()
