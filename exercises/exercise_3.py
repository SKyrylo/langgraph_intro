from typing import TypedDict
from langgraph.graph import StateGraph


class AgentState(TypedDict):
    name: str
    age: int
    skills: str
    output: str


def greeting_node(state: AgentState) -> AgentState:
    """A node that greets a user by their name."""

    state['output'] = f"{state['name']}, welcome to the system!"
    return state


def describe_age(state: AgentState) -> AgentState:
    """A node that describes the user's age."""

    state['output'] += f"\nYou are {state['age']} years old."
    return state


def list_skills(state: AgentState) -> AgentState:
    """A node that lists the user's skills in a formatted string."""

    state['output'] += f"\nYou have skills in: {state['skills']}"
    return state


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("greet", greeting_node)
    graph.add_node("age", describe_age)
    graph.add_node("skills", list_skills)

    graph.set_entry_point("greet")
    graph.add_edge("greet", "age")
    graph.add_edge("age", "skills")
    graph.set_finish_point("skills")

    app = graph.compile()

    result = app.invoke({"name": "Kyrylo", "age": 20, "skills": "Python, Machine Learning, and LangGraph."})

    print(result['output'])
