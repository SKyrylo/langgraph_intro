from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class AgentState(TypedDict):
    number1: int
    operation: str
    number2: int
    result: int


def adder(state: AgentState) -> AgentState:
    """This node adds two numbers."""

    state['result'] = state['number1'] + state['number2']
    return state


def subtractor(state: AgentState) -> AgentState:
    """This node subtracts two numbers."""

    state['result'] = state['number1'] - state['number2']
    return state


def decide_next_node(state: AgentState) -> AgentState:
    """This node will select the next node of the graph."""

    if state['operation'] == '+':
        return "adder"
    elif state['operation'] == '-':
        return "subtractor"


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("adder", adder)
    graph.add_node("subtractor", subtractor)
    graph.add_node("decider", lambda state: state)

    graph.add_edge(START, "decider")
    graph.add_conditional_edges(
        "decider",
        decide_next_node,
        {
            "adder": "adder",
            "subtractor": "subtractor"
        }
    )
    graph.add_edge("adder", END)
    graph.add_edge("subtractor", END)

    app = graph.compile()

    initial_state = AgentState(
        number1=10,
        operation="-",
        number2=5
    )
    result = app.invoke(initial_state)

    print(result)
