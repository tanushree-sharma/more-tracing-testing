import asyncio
from dotenv import load_dotenv

load_dotenv("../.env")

from claude_agent_sdk import tool, create_sdk_mcp_server, ClaudeAgentOptions, ClaudeSDKClient, AssistantMessage, ResultMessage
from langsmith.integrations.claude_agent_sdk import configure_claude_agent_sdk
from langsmith import traceable

# Configure LangSmith tracing
configure_claude_agent_sdk()


# 1. Define a custom tool
@tool("get_horoscope", "Get today's horoscope for an astrological sign.", {"sign": str})
async def get_horoscope(args):
    sign = args["sign"]
    return {"content": [{"type": "text", "text": f"{sign}: Next Tuesday you will befriend a baby otter."}]}

async def main():
    # 2. Register the tool in an in-process MCP server
    server = create_sdk_mcp_server(
        name="horoscope-tools",
        version="1.0.0",
        tools=[get_horoscope],
    )

    options = ClaudeAgentOptions(
        mcp_servers={"horoscope-tools": server},
        allowed_tools=["mcp__horoscope-tools__get_horoscope"],
    )

    # 3. Run the agent with the custom tool
    async with ClaudeSDKClient(options=options) as client:
        await client.query("What is my horoscope? I am an Aquarius.")

        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if hasattr(block, "text"):
                        print(block.text)
                    elif hasattr(block, "name"):
                        print(f"Tool: {block.name}")
            elif isinstance(message, ResultMessage):
                print(f"Done: {message.subtype}")


asyncio.run(main())
