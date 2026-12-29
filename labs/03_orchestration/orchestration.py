"""Three ways to orchestrate the RAG app's functions: sequential, conditional, agentic."""

import logging
import os
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # Use the cached model; never download.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
logging.disable(logging.WARNING)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import httpx

from rag.chat import INSTRUCTIONS, build_prompt, retrieve_tasks
from utils.llm import chat as answer_with

OLLAMA_MODEL = "granite4.2:3b"  # Routes and picks tools.
STATUSES = ("pending", "in_progress", "blocked", "completed")


def chat(messages, tools=None):
    body = {"model": OLLAMA_MODEL, "messages": messages, "tools": tools or [],
            "stream": False, "options": {"temperature": 0}}
    return httpx.post("http://localhost:11434/api/chat", json=body, timeout=120).raise_for_status().json()["message"]


def sequential(question):
    """Code decides: always the same three steps."""
    return answer_with(INSTRUCTIONS + "\n\n" + build_prompt(question, retrieve_tasks(question)), question)


def conditional(question):
    """The model picks a route, code runs it."""
    route = chat([{"role": "user", "content":
        f"Is this about a team's work tasks? Reply only yes or no.\n\n{question}"}])["content"]
    print("  route:", route.strip())
    if route.strip().lower().startswith("yes"):
        return sequential(question)
    return chat([{"role": "user", "content": question}])["content"]


def tool(name, description, argument):
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": {argument: {"type": "string"}}, "required": [argument]}}}


TOOLS = [tool("search_tasks", "Find tasks by topic.", "query"),
         tool("tasks_by_status", f"List tasks with a status: {', '.join(STATUSES)}.", "status")]


def run_tool(name, args):
    """Code checks what the model asked for before running it (hybrid)."""
    if name == "search_tasks" and args.get("query"):
        return build_prompt(args["query"], retrieve_tasks(args["query"]))
    if name == "tasks_by_status" and args.get("status") in STATUSES:
        everything = retrieve_tasks("tasks", top_k=1000)  # A large top_k returns every task.
        return str([task for task in everything if task["status"] == args["status"]])
    return "Error: unknown tool or invalid argument."


def agentic(question, max_steps=4):
    """The model chooses tools until it can answer, within a step limit."""
    messages = [{"role": "system", "content": "Answer using the tools. Never invent tasks."},
                {"role": "user", "content": question}]
    for _ in range(max_steps):
        reply = chat(messages, TOOLS)
        messages.append(reply)
        if not reply.get("tool_calls"):
            return reply["content"]
        for call in reply["tool_calls"]:
            name, args = call["function"]["name"], call["function"]["arguments"]
            print(f"  tool: {name}({args})")
            messages.append({"role": "tool", "tool_name": name, "content": run_tool(name, args)})
    return "Stopped: step limit reached."


DEMO = [
    (sequential, "Which tasks involve authentication?"),
    (conditional, "Who is writing the onboarding guide?"),
    (conditional, "What is 12 times 8?"),
    (agentic, "Which tasks are blocked?"),
]

if __name__ == "__main__":
    # Pass your own question to send it through all three patterns.
    if len(sys.argv) > 1:
        DEMO = [(pattern, sys.argv[1]) for pattern in (sequential, conditional, agentic)]
    for orchestrate, question in DEMO:
        print(f"\n=== {orchestrate.__name__}: {question}")
        print(orchestrate(question))
