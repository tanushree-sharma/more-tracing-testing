import os
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

import anthropic
from langsmith import traceable
from langsmith.wrappers import wrap_anthropic

client = wrap_anthropic(anthropic.Anthropic())


# 1. Define the tool schema and implementation
tools = [
    {
        "name": "get_horoscope",
        "description": "Get today's horoscope for an astrological sign.",
        "input_schema": {
            "type": "object",
            "properties": {
                "sign": {
                    "type": "string",
                    "description": "An astrological sign like Taurus or Aquarius",
                },
            },
            "required": ["sign"],
        },
    }
]

@traceable(name="get_horoscope", run_type="tool")
def get_horoscope(sign: str) -> str:
    return f"{sign}: Next Tuesday you will befriend a baby otter."


@traceable(name="Anthropic API")
def main(input: list):
    # 2. Call the model with tools
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        tools=tools,
        messages=input,
    )

    # 3. Handle tool calls
    input.append({"role": "assistant", "content": response.content})

    for block in response.content:
        if block.type == "tool_use" and block.name == "get_horoscope":
            result = get_horoscope(block.input["sign"])

            # 4. Send tool result back to the model
            input.append({
                "role": "assistant",
                "content": [{"type": "tool_result", "tool_use_id": block.id, "content": result}],
            })

    # 5. Get the final response
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        tools=tools,
        messages=input,
    )

    print(response.content[0].text)
    return response


messages = [{"role": "user", "content": "What is my horoscope? I am an Aquarius."}]

main(input=messages)
