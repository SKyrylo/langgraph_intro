from typing import TypedDict, Dict, List
from langgraph.graph import StateGraph, START, END
import random


class AgentState(TypedDict):
    name: str
    number: List[int]
    counter: int


def greeting_node(state: AgentState) -> AgentState:
    """A node to greet the user by their name."""

    state['name'] = f"Hi there, {state['name']}"
    state['counter'] = 0
    return state


def random_node(state: AgentState) -> AgentState:
    """A node to generate a random number and add it to the list."""

    state['number'].append(random.randint(0, 10))
    state['counter'] += 1
    return state


def should_continue(state: AgentState) -> AgentState:
    """Function to decide what to do next."""

    if state['counter'] < 5:
        return "loop"
    else:
        return "exit"


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("greeting", greeting_node)
    graph.add_node("random", random_node)

    graph.add_edge(START, "greeting")
    graph.add_edge("greeting", "random")
    graph.add_conditional_edges(
        "random",
        should_continue,
        {
            "loop": "random",
            "exit": END
        }
    )

    app = graph.compile()

    state = AgentState(
        name="Kyrylo",
        number=[20],
        counter=0
    )
    result = app.invoke(state)

    print(result)
