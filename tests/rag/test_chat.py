"""End-to-end test for rag.chat.user_chat. Nothing is mocked.

It reads the real database/tasks.db and calls the real OpenAI embedding and chat
models, so it needs OPENAI_API_KEY in .env, a vectorized database (run
src/database/vectorize_data.py), and it costs a few API calls.

Run from the repo root: python -m unittest tests.rag.test_chat
"""

import sys
import unittest
from pathlib import Path

# Make `rag` and `utils` importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from rag import chat as rag_chat  # noqa: E402


class UserChatTest(unittest.TestCase):

    def test_user_chat_answers_from_real_retrieved_tasks(self):

        request = rag_chat.ChatRequest(question="security")

        result = rag_chat.user_chat(request)

        tasks = result["retrieved_tasks"]
        for task in tasks:
            print(task["id"], task["task_desc"])

        self.assertTrue({1, 2, 3} <= {task["id"] for task in tasks})


if __name__ == "__main__":
    unittest.main()
