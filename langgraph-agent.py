import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from typing import Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, MessagesState
from langgraph.prebuilt import ToolNode


# 1. Define a custom tool
@tool
def get_horoscope(sign: str) -> str:
    """Get today's horoscope for an astrological sign."""
    return f"{sign}: Next Tuesday you will befriend a baby otter."


tools = [get_horoscope]
tool_node = ToolNode(tools)
model = ChatOpenAI(model="gpt-4.1-mini").bind_tools(tools)


# 2. Define the graph
def call_model(state: MessagesState):
    response = model.invoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: MessagesState) -> Literal["tools", "__end__"]:
    return "tools" if state["messages"][-1].tool_calls else "__end__"

workflow = StateGraph(MessagesState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)
workflow.add_edge("__start__", "agent")
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("tools", "agent")

app = workflow.compile()


# 3. Run the agent — LangSmith tracing is automatic via LANGSMITH_TRACING env var
result = app.invoke({"messages": [HumanMessage(content="What is my horoscope? I am an Aquarius.")]})
print(result["messages"][-1].content)
