from typing import TypedDict, Optional
from langgraph.graph import StateGraph


class AgentState(TypedDict):
    name : str
    message : Optional[str]


def compliment_node(state: AgentState) -> AgentState:
    """A node that compliments the user's name."""

    state['message'] = f"You look beautiful today, {state['name']}"
    return state


graph = StateGraph(AgentState)

graph.add_node("complimenter", compliment_node)

graph.set_entry_point("complimenter")
graph.set_finish_point("complimenter")

app = graph.compile()

result = app.invoke({"name": "Kyrylo"})

print(result)
