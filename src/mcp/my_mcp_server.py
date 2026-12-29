import sys
from pathlib import Path

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/
from utils.mlflow_utils import setup_mlflow, trace

# MLflow: trace the server side. This is a separate process from the client, so
# its traces appear in their own experiment.
setup_mlflow("MCP Server")

# 1. Initialize MCP server
mcp = FastMCP("Learning MCP Server")


# 2. Define MCP tools

@mcp.tool
@trace  # MLflow span for each call. Keep it below @mcp.tool.
def multiply(a: int, b: int) -> int:
    """Multiply two numbers together."""
    return a * b


@mcp.tool
@trace
def get_weather(city: str) -> str:
    """Fetch the current weather for a given city."""
    return f"It's 68°F and sunny in {city}."


# 3. Start MCP server
if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=9070
    )
