# Agent notes (2026-12-26)

## What we did

1. **Installed the dependencies** from `requirements.txt` into the project's
   `.venv` (Python 3.12.8). `pip check` reported no broken requirements. New
   packages included `langchain` 1.7.1, `langchain-openai` 1.8.11 and
   `python-dotenv` 1.2.5.

   ```bash
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Read `src/my_agent.py`**, a small LangChain agent using `gpt-4.1-mini` with
   two tools: `multiply` and `get_weather` (a stub that always returns 68°F and
   sunny). It loads its settings from `.env`. We did not run it.

3. **Wrote five discussion questions** about it (below).

## Five questions

1. **Who is really deciding?** The model chooses which tool to call, but Python
   runs it. In what sense is the agent acting, and where does responsibility sit
   if it picks the wrong tool or argument?

2. **Why would a model use a calculator for 2 × 3?** It can answer that unaided.
   What does "use tools whenever needed" mean when the model has to judge its own
   limits, and how would you test whether it judges them well?

3. **Can an agent tell when a tool is lying?** `get_weather` returns the same
   weather for any city. Should the model question implausible results, or is
   trusting its tools part of the design? What changes if a tool returns text
   written by a stranger?

4. **How much is the docstring part of the program?** The names, type hints and
   docstrings are what the model sees when choosing a tool. If rewording a
   sentence changes behavior, what does it mean to debug or version this code?

5. **When should this be an agent at all?** The RAG server (`src/server.py`)
   follows a fixed path (retrieve, then generate), while the agent lets the model
   choose its path. What do you gain in flexibility, what do you lose in
   predictability, and where would you draw the line?

## Try it

For question 3, change `get_weather` to return something absurd, such as 500°F
and snowing, and see whether the final answer pushes back.
