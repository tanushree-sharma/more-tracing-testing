import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from deepagents import create_deep_agent


# 1. Define a custom tool
def get_horoscope(sign: str) -> str:
    """Get today's horoscope for an astrological sign."""
    return f"{sign}: Next Tuesday you will befriend a baby otter."


# 2. Create the agent — LangSmith tracing is automatic via LANGSMITH_TRACING env var
agent = create_deep_agent(
    tools=[get_horoscope],
    system_prompt="You are a horoscope assistant. Use the get_horoscope tool to answer questions.",
)

configured_agent = agent.with_config({"run_name": "LangChainDeepAgents"})

# 3. Run the agent
result = configured_agent.invoke({
    "messages": [{"role": "user", "content": "What is my horoscope? I am an Aquarius."}]
})
print(result["messages"][-1].content)
