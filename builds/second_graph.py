from typing import TypedDict, List
from langgraph.graph import StateGraph


class AgentState(TypedDict):
    values: List[int]
    name: str
    result: str


def process_values(state: AgentState) -> AgentState:
    """A node that handles multiple different inputs."""

    # print(state)
    state["result"] = f"Hi there {state["name"]}, the sum of your values is {sum(state['values'])}."
    # print(state)
    return state


graph = StateGraph(AgentState)

graph.add_node("processer", process_values)

graph.set_entry_point("processer")
graph.set_finish_point("processer")

app = graph.compile()

result = app.invoke({"values": [1, 2, 3, 4], "name": "Kyrylo"})

print(result['result'])
