import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from langchain.agents import create_agent
from langchain.tools import tool


# 1. Define a custom tool
@tool
def get_horoscope(sign: str) -> str:
    """Get today's horoscope for an astrological sign.

    Args:
        sign: An astrological sign like Taurus or Aquarius.
    """
    return f"{sign}: Next Tuesday you will befriend a baby otter."


# 2. Create the agent — LangSmith tracing is automatic via LANGSMITH_TRACING env var
agent = create_agent("openai:gpt-4.1-mini", tools=[get_horoscope])

configured_agent = agent.with_config({"run_name": "LangChainCreateAgent"})


# 3. Run the agent
result = configured_agent.invoke({
    "messages": [{"role": "user", "content": "What is my horoscope? I am an Aquarius."}]
})
print(result["messages"][-1].content)
