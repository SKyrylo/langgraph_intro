from typing import TypedDict
from langgraph.graph import StateGraph


class AgentState(TypedDict):
    name: str
    age: str
    final: str


def first_node(state: AgentState) -> AgentState:
    """This is the first node of our sequence."""

    state['final'] = f"Hi, {state['name']}!"
    return state


def second_node(state: AgentState) -> AgentState:
    """This is the second node of our sequence."""

    state['final'] = state['final'] + "\n" + f"You are {state['age']} years old."
    return state


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("node1", first_node)
    graph.add_node("node2", second_node)

    graph.set_entry_point("node1")
    graph.add_edge("node1", "node2")
    graph.set_finish_point("node2")

    app = graph.compile()

    result = app.invoke({"name": "Kyrylo", "age": 20})

    print(result['final'])
