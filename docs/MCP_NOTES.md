# MCP: what, why and how

## In one sentence

The Model Context Protocol (MCP) is an open standard that lets an AI application
discover and call tools that live in a separate program.

## What

Three parts:

| Part | Job | Here |
|---|---|---|
| Server | Offers tools and runs them | `src/mcp/my_mcp_server.py` (FastMCP, port 9070) |
| Client | Connects, lists tools, calls them | `MultiServerMCPClient` in `src/mcp/my_mcp_client.py` |
| Model | Decides which tool to ask for | `gpt-4.1-mini` |

The model never talks to the MCP server. It only asks for a tool; the client
makes the call.

Servers can also offer *resources* (data to read) and *prompts* (reusable
templates). This project uses only tools.

## Why

Without a standard, every application writes its own connection code for every
tool. With MCP, a tool is written once and any MCP-capable application can use it.

```mermaid
flowchart LR
    subgraph before["Without MCP: each app wires each tool"]
        A1["App A"] --> T1["Tool 1"]
        A1 --> T2["Tool 2"]
        A2["App B"] --> T1
        A2 --> T2
    end
    subgraph after["With MCP: one shared protocol"]
        B1["App A"] --> P(("MCP"))
        B2["App B"] --> P
        P --> S1["Tool 1"]
        P --> S2["Tool 2"]
    end
```

A common comparison is USB: one plug shape, many devices.

### Our own before and after

| | `src/agent/my_agent.py` | MCP version |
|---|---|---|
| Where tools live | Inside the agent script | In a separate server |
| How the agent gets them | Listed in the code | Asked for at run time |
| Adding a tool | Edit the agent | Edit the server; restart it and rerun the client |
| Reuse by another app | Copy the code | Connect to the server |
| Cost | Simple | A second process and a network hop |

For two small functions used by one script, MCP is more than you need. It pays off
when tools are shared, owned by someone else or written in another language.

## How

```mermaid
sequenceDiagram
    participant C as Client (my_mcp_client.py)
    participant S as Server (my_mcp_server.py)
    participant M as gpt-4.1-mini
    C->>S: initialize
    S-->>C: what I support
    C->>S: tools/list
    S-->>C: multiply, get_weather + input types
    C->>M: question + tool descriptions
    M-->>C: call multiply(2, 3), get_weather("Dublin")
    C->>S: tools/call (once per tool)
    S-->>C: 6, "It's 68°F and sunny in Dublin."
    C->>M: the results
    M-->>C: final answer
```

- Messages are JSON-RPC 2.0.
- We use the HTTP transport at `http://localhost:9070/mcp`. The other common
  transport is `stdio`, where the client starts the server as a child process.
- FastMCP builds each tool's description and input types from the function's name,
  type hints and docstring.

In the code:

```python
# Server: a decorator turns a function into an MCP tool
@mcp.tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers together."""

# Client: tools are discovered, not hard-coded
tools = await client.get_tools()
```

## Demo

Terminal 1:

```bash
source .venv/bin/activate
python src/mcp/my_mcp_server.py
```

Terminal 2:

```bash
source .venv/bin/activate
python src/mcp/my_mcp_client.py
```

The client needs `OPENAI_API_KEY` in `src/.env`.

Point out, in order:

1. The client lists two tools it has no code for.
2. The answer includes "68°F and sunny", which comes from the server's stub.
3. The server's terminal logs each request.

The server logs `Error in standalone SSE writer` when a client session closes. The
results still arrive.

## Questions you might get

**Is MCP the same as tool calling?** No. Tool calling is how a model asks for a
function. MCP is how an application finds and runs functions from another program.

**Does MCP make the model smarter?** No. It only changes where tools come from.

**Who made it?** Anthropic introduced it in late 2024. It is open, and this demo
uses it with an OpenAI model.

**Is it safe?** Not automatically. Our server listens on `0.0.0.0` with no
authentication, so others on the network who can reach this machine can call it.
Use `127.0.0.1` for local work. Only connect to servers you trust: their tool
descriptions and results go to the model.

**Is the weather real?** No. `get_weather` returns a fixed sentence.


Here are five sentences, with one correction: the method is **`tools/call`**, not `tools/invoke`. LangChain does have `.invoke()` and `.ainvoke()`, so the two are easy to mix up.

1. **What:** The Model Context Protocol (MCP) is an open standard that lets an AI application discover and use tools that live in a separate program.
2. **Why:** Without it, each application needs its own integration code for each tool, but with MCP a tool is written once and any MCP-capable application can use it.
3. **How (parts):** An MCP server offers the tools and runs them, while an MCP client inside the application connects to the server on the model's behalf.
4. **How (discovery):** The client sends `tools/list` to get each tool's name, description and input types, which it passes to the model.
5. **How (execution):** When the model chooses a tool, the client sends `tools/call` with the arguments, the server runs the function, and the result goes back to the model.