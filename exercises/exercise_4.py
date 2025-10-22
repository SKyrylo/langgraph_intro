from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class AgentState(TypedDict):
    num1: int
    num2: int
    num3: int
    num4: int
    op1: str
    op2: str
    result1: int
    result2: int


def adder1(state: AgentState) -> AgentState:
    """This node adds the first and second number."""

    state['result1'] = state['num1'] + state['num2']
    return state


def adder2(state: AgentState) -> AgentState:
    """This node adds the third and fourth number."""

    state['result2'] = state['num3'] + state['num4']
    return state


def sub1(state: AgentState) -> AgentState:
    """This node subtracts the first and second number."""

    state['result1'] = state['num1'] - state['num2']
    return state


def sub2(state: AgentState) -> AgentState:
    """This node subtracts the third and fourth number."""

    state['result2'] = state['num3'] - state['num4']
    return state


def decider1(state: AgentState) -> AgentState:
    """This node decides which operation to perform on the first two numbers."""

    if state['op1'] == '+':
        return "adder1"
    elif state['op1'] == '-':
        return "sub1"


def decider2(state: AgentState) -> AgentState:
    """This node decides which operation to perform on the second two numbers."""

    if state['op2'] == '+':
        return "adder2"
    elif state['op2'] == '-':
        return "sub2"


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("decider1", lambda state: state)
    graph.add_node("adder1", adder1)
    graph.add_node("sub1", sub1)
    graph.add_node("decider2", lambda state: state)
    graph.add_node("adder2", adder2)
    graph.add_node("sub2", sub2)

    graph.add_edge(START, "decider1")
    graph.add_conditional_edges(
        "decider1",
        decider1,
        {
            "adder1": "adder1",
            "sub1": "sub1"
        }
    )
    graph.add_edge("adder1", "decider2")
    graph.add_edge("sub1", "decider2")
    graph.add_conditional_edges(
        "decider2",
        decider2,
        {
            "adder2": "adder2",
            "sub2": "sub2"
        }
    )
    graph.add_edge("adder2", END)
    graph.add_edge("sub2", END)

    app = graph.compile()

    initialized_state = AgentState(
        num1=10,
        num2=5,
        num3=7,
        num4=2,
        op1='-',
        op2='+',
        result1=0,
        result2=0
    )

    result = app.invoke(initialized_state)

    print(result)
