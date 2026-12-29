import mlflow
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from mlflow.langchain import autolog

load_dotenv(override=True)

# Send a trace of every run to the local MLflow server.
# Use 127.0.0.1, not localhost: on macOS, AirPlay answers on localhost:5000.
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("My Agent")
autolog()  # Trace LangChain calls.


# 1. Define your tools
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers together."""
    return a * b


@tool
def get_weather(city: str) -> str:
    """Fetch the current weather for a given city."""
    return f"It's 68°F and sunny in {city}."


# 2. Initialize your model
llm = ChatOpenAI(model="gpt-4.1-mini")
# Alternatively, use a provider string shorthand like: model="openai:gpt-4o"

# 3. Create the agent
agent = create_agent(
    model=llm,
    tools=[multiply, get_weather],
    system_prompt="You are a helpful assistant. Use tools whenever needed.",
)

# 4. Run the agent
response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Multiply 2 x 3 and What's the weather in Dublin?",
        }
    ]
})

# Print the final message
print(response["messages"][-1].content)