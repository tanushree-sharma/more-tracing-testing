import asyncio
from dotenv import load_dotenv

import os
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from agents import Agent, Runner, function_tool, set_trace_processors
from langsmith.integrations.openai_agents_sdk import OpenAIAgentsTracingProcessor


# 1. Define a custom tool
@function_tool
def get_horoscope(sign: str) -> str:
    """Get today's horoscope for an astrological sign.

    Args:
        sign: An astrological sign like Taurus or Aquarius.
    """
    return f"{sign}: Next Tuesday you will befriend a baby otter."


async def main():
    # 2. Create an agent with the custom tool
    agent = Agent(
        name="Horoscope Agent",
        instructions="You are a horoscope assistant. Use the get_horoscope tool to answer questions.",
        tools=[get_horoscope],
    )

    # 3. Run the agent
    result = await Runner.run(agent, "What is my horoscope? I am an Aquarius.")
    print(result.final_output)


# Configure LangSmith tracing
set_trace_processors([OpenAIAgentsTracingProcessor()])
asyncio.run(main())
