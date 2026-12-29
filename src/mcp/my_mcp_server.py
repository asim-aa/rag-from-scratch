from fastmcp import FastMCP

# 1. Initialize MCP server
mcp = FastMCP("Learning MCP Server")


# 2. Define MCP tools

@mcp.tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers together."""
    return a * b


@mcp.tool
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
