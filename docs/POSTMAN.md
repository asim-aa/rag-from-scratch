# Testing with Postman

Use the Postman **desktop app**, which can reach `localhost`.

| Part | Test in Postman? | Address |
|---|---|---|
| RAG API | Yes | `http://localhost:9010/chat` |
| MCP server | Yes | `http://localhost:9070/mcp` |
| Agent (`src/agent/my_agent.py`) | No, it is a script with no web address | |

Menu names may differ slightly between Postman versions.

## Before you start

Put your OpenAI key in `src/.env`, then open a terminal:

```bash
cd rag-from-scratch      # use the path where you cloned it
source .venv/bin/activate
```

## Part 1: RAG API

### Step 1. Start the server

```bash
cd src
python -m rag.chat
```

Wait for `Uvicorn running on http://127.0.0.1:9010`. Leave the terminal open.

### Step 2. Create the request

1. Click **New**, then **HTTP**.
2. Change `GET` to **POST**.
3. Enter the URL `http://localhost:9010/chat`.
4. Open **Body**, choose **raw**, then choose **JSON** from the dropdown.
5. Paste:

```json
{"question": "Which tasks involve authentication?"}
```

### Step 3. Send it

Click **Send**. Expect status `200` and a body with:

- `answer`: the model's reply, which should mention two-factor authentication
- `retrieved_tasks`: the four records the model was given, each with a score

### Step 4. Try other bodies

| Body | Expected status | Expected result |
|---|---|---|
| `{"question": "Who handles payroll?"}` | `200` | Says there is no information |
| `{"question": "   "}` | `422` | Question is too short |
| `{}` | `422` | Field required |

### Step 5. Add an automatic check (optional)

For the authentication question, open **Scripts**, then **Post-response**, paste
this and send again. Results appear under **Test Results**.

```javascript
pm.test("status is 200", () => pm.response.to.have.status(200));
pm.test("mentions two-factor", () =>
    pm.expect(pm.response.json().answer.toLowerCase()).to.include("two-factor"));
```

## Part 2: MCP server

### Step 1. Start the server

In a second terminal (after the two setup commands above):

```bash
python src/mcp/my_mcp_server.py
```

### Step 2. Connect

1. Click **New**, then **MCP**.
2. Set the transport to **HTTP**.
3. Enter `http://localhost:9070/mcp` and click **Connect**.

You should see two tools: `multiply` and `get_weather`.

### Step 3. Run the tools

| Tool | Input | Expected |
|---|---|---|
| `multiply` | `a` = 17, `b` = 23 | `391` |
| `get_weather` | `city` = Cork | `It's 68°F and sunny in Cork.` |

No OpenAI key is needed for this part, and the weather is a fixed sentence.

## If something goes wrong

| You see | Fix |
|---|---|
| `ECONNREFUSED` or "could not connect" | Start the server, and check the port |
| `address already in use` | A server is already running; use it, or stop it with `Ctrl+C` |
| `404 Not Found` | The API path is `/chat`; the MCP path is `/mcp` |
| `405 Method Not Allowed` | Change the method to POST |
| `422` on a normal question | Check the body is **raw JSON** and the key is `question` |
| `503` with `OpenAI ... failed` | Check `OPENAI_API_KEY` in `src/.env` and your connection |
| `No module named 'utils'` | Run `cd src`, then `python -m rag.chat` |

Stop a server with `Ctrl+C`.
