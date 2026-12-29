import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv(override=True)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/
from utils.mlflow_utils import setup_mlflow

# MLflow: trace the agent side, including its calls to MCP tools.
setup_mlflow("MCP")


async def main():

    # 1. Connect to your existing MCP server
    client = MultiServerMCPClient(
        {
            "my_server": {
                "transport": "http",
                "url": "http://localhost:9070/mcp"
            }
        }
    )

    # 2. Discover tools from MCP server
    tools = await client.get_tools()

    print("Discovered MCP tools:")
    for t in tools:
        print(f"- {t.name}: {t.description}")

    # 3. Initialize model
    llm = ChatOpenAI(model="gpt-4.1-mini")

    # 4. Create agent using MCP tools
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="You are a helpful assistant. Use tools whenever needed."
    )

    # 5. Invoke agent
    response = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": "Multiply 2 x 3 and What's the weather in Dublin?"
            }
        ]
    })

    # 6. Print response
    print("\nFinal Answer:")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
