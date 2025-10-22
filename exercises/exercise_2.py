from typing import TypedDict, List, Literal, Union
from langgraph.graph import StateGraph
from operator import add, sub, mul, truediv
from functools import reduce


class AgentState(TypedDict):
    values: List[int]
    name: str
    operation: Literal["+", "-", "*", "/"]
    result: Union[int, float]


ops = {"+": add,
       "-": sub,
       "*": mul,
       "/": truediv}


def operation_node(state: AgentState) -> AgentState:
    """A node that performs a specified operation on a list of values."""

    answer = reduce(ops[state["operation"]], state["values"])
    state["result"] = f"Hi {state['name']}, your answer is: {answer}"
    return state


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("math_op", operation_node)

    graph.set_entry_point("math_op")
    graph.set_finish_point("math_op")

    app = graph.compile()

    result = app.invoke({"values": [1, 2, 3, 4], "name": "Kyrylo", "operation": "*"})

    print(result['result'])
