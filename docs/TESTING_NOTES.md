# Testing: what, why, how

## What

A test sends the app something and checks what comes back. Ours is
[tests/rag/test_chat.py](../tests/rag/test_chat.py): it asks "security" and
checks that tasks 1, 2 and 3 are retrieved.

## Why

- **It saves checking by hand.** One command repeats the check after every change.
- **It catches things breaking.** Change `TOP_K`, the embedding model, the
  database or a library, and the app can get worse while still returning `200 OK`.
- **It makes you state what "correct" means.** Ours showed that the backup task
  (4) ranks above the login bug (1) for "security". Passing does not fix that
  ranking: with `TOP_K = 3`, the login bug would be missed.

## Types

| Type | What it uses | Good for | Downside |
|---|---|---|---|
| Unit | Fake OpenAI and fake data | Bugs in your code, such as a blank question getting through | Cannot tell if search finds the right tasks |
| End-to-end (ours) | The real database and OpenAI | Whether the whole app works | Slower, costs money, can fail because of the network or your data |
| Eval ([labs/02_evals](../labs/02_evals/README.md)) | Many questions, scored | How good the answers are | A score, not pass or fail |

Run unit tests often, end-to-end tests before you push, and evals when you change
something that affects search or answers, such as the model or the prompt.
(This project currently has the end-to-end test and the evals, no unit tests.)

## How to run it

From the project folder:

```bash
source .venv/bin/activate
python -m unittest tests.rag.test_chat
```

It needs `OPENAI_API_KEY` in `src/.env` and a vectorized database, and each run
costs a little. A passing run ends in `OK`.

To do the same check in Postman, see [POSTMAN.md](POSTMAN.md) for starting the
server, then send `POST http://127.0.0.1:9010/chat` with the body
`{"question": "security"}` and this under **Scripts → Post-response**:

```javascript
pm.test("finds the sign-in tasks", () => {
    const ids = pm.response.json().retrieved_tasks.map(task => task.id);
    pm.expect(ids).to.include.members([1, 2, 3]);
});
```

One limit: both check only which tasks were retrieved, not what the answer says.
The model could leave a task out and the check would still pass.

## How a test grows into evals

```mermaid
flowchart LR
    A[One question<br/>pass or fail] --> B[More questions] --> C[Count the passes<br/>check the answer too] --> D[Evals:<br/>a score to compare]
```

**1. Add more questions.** Each case is a question and the tasks that should be found:

```python
CASES = [
    ("security", {1, 2, 3}),
    ("backups", {4}),
]
```

**2. Count instead of stopping at the first failure**, and look at both search and
the answer:

```python
found = answered = 0
for question, expected in CASES:
    result = rag_chat.user_chat(rag_chat.ChatRequest(question=question))
    ids = {task["id"] for task in result["retrieved_tasks"]}
    found += expected <= ids                            # did search find them?
    answered += "password" in result["answer"].lower()  # does the answer mention it?
print(f"search {found}/{len(CASES)}, answer {answered}/{len(CASES)}")
```

The `"password"` check only suits the security question. In a real set, each case
also lists the words its answer must contain.

A test asks **"is it broken?"**. An eval asks **"how good is it, and did my change
make it better?"**

**3. Use the finished version.** [eval_rag.py](../labs/02_evals/eval_rag.py) has
15 cases, scores the answers and logs the scores to [MLflow](MLFLOW_RUN.md):

1. Run the evals and note the score.
2. Change one thing, such as `TOP_K` or the instructions.
3. Run them again and compare in MLflow.

When you find a bad answer while using the app, add it as a new case. That is how
an eval set grows.
