import os
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from openai import OpenAI
from langsmith.wrappers import wrap_openai
from langsmith import traceable

client = wrap_openai(OpenAI())


# 1. Define the tool schema and implementation
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_horoscope",
            "description": "Get today's horoscope for an astrological sign.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sign": {
                        "type": "string",
                        "description": "An astrological sign like Taurus or Aquarius",
                    },
                },
                "required": ["sign"],
            },
        },
    }
]

@traceable(name="get_horoscope", run_type="tool")
def get_horoscope(sign: str) -> str:
    return f"{sign}: Next Tuesday you will befriend a baby otter."


@traceable(name="OpenAI Chat Completions")
def main(input: str):

    # 2. Call the model with tools
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        tools=tools,
        messages=input,
    )

    # 3. Handle tool calls
    response_message = response.choices[0].message
    input.append(response_message)

    for tool_call in response_message.tool_calls or []:
        if tool_call.function.name == "get_horoscope":
            args = json.loads(tool_call.function.arguments)
            result = get_horoscope(args["sign"])

            # 4. Send tool result back to the model
            input.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

    # 5. Get the final response
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        tools=tools,
        messages=input,
    )

    return response.choices

messages = [{"role": "user", "content": "What is my horoscope? I am an Aquarius."}]

main(input=messages)
