from typing import TypedDict, Sequence, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, ToolMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


@tool 
def add(a: int, b: int) -> int:
    """This is an addition function that adds two numbers together."""

    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """This is a multiplication function that multiplies two numbers together."""

    return a * b


tools = [add, multiply]

model = ChatGroq(model="llama-3.3-70b-versatile").bind_tools(tools)


def model_call(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(
        content="You are my AI assistant. Please answer my query to the best of your ability."
    )
    response = model.invoke([system_prompt] + state['messages'])
    return {"messages": [response]}


def should_continue(state: AgentState) -> AgentState:
    messages = state['messages']
    last_message = messages[-1]

    if not last_message.tool_calls:
        return "end"
    else:
        return "continue"


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    tool_node = ToolNode(tools=tools)
    graph.add_node("tools", tool_node)
    graph.add_node("my_agent", model_call)

    graph.set_entry_point("my_agent")
    graph.add_conditional_edges(
        "my_agent",
        should_continue,
        {
            "end": END,
            "continue": "tools"
        }
    )
    graph.add_edge("tools", "my_agent")

    agent = graph.compile()

    def print_stream(stream):
        for s in stream:
            message = s['messages'][-1]
            if isinstance(message, tuple):
                print(message)
            else:
                message.pretty_print()
    
    inputs = {"messages": [("user", "Add 42 + 13. Then multiply by 5. Also tell me a joke please.")]}
    print_stream(agent.stream(inputs, stream_mode='values'))
 