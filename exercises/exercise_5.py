from typing import TypedDict, List
from langgraph.graph import StateGraph, END
import random


class AgentState(TypedDict):
    player_name: str
    number: int
    guesses: List[int]
    attempts: int
    lower_bound: int
    higher_bound: int


def setup_node(state: AgentState) -> AgentState:
    """A node that makes the game setup."""

    state['attempts'] = 0
    state['guesses'] = []
    state['lower_bound'] = 1
    state['higher_bound'] = 20
    return state


def guess_node(state: AgentState) -> AgentState:
    """A node that makes a guess and adds it to the guesses list."""

    state['guesses'].append(random.randint(state['lower_bound'], state['higher_bound']))
    state['attempts'] += 1
    return state


def hint_node(state: AgentState) -> AgentState:
    """Node to adjust the lower or upper bounds."""

    if state['guesses'][-1] < state['number']:
        state['lower_bound'] = state['guesses'][-1] + 1
        print(f"Attempt {state['attempts']}: the guess was {state['guesses'][-1]}. Hint: try a higher number.")
        print(f"New range: {state['lower_bound']} - {state['higher_bound']}")
        print(30 * "-")
    elif state['guesses'][-1] > state['number']:
        state['higher_bound'] = state['guesses'][-1] - 1
        print(f"Attempt {state['attempts']}: the guess was {state['guesses'][-1]}. Hint: try a lower number.")
        print(f"New range: {state['lower_bound']} - {state['higher_bound']}")
        print(30 * "-")
    elif state['guesses'][-1] == state['number']:
        state['lower_bound'] = state['guesses'][-1]
        state['higher_bound'] = state['guesses'][-1]
    
    return state


def check_func(state: AgentState) -> AgentState:
    """Function to decide the next node of the loop"""

    if state['attempts'] == 7:
        print(f"Unfortunately, {state['player_name']} hasn't guessed the number in 7 attempts. The number was: {state['number']}.")
        return "exit"
    elif state['guesses'][-1] == state['number']:
        print(f"Yay! {state['player_name']} has guessed the number! The number was: {state['number']}.")
        return "exit"
    else:
        return "loop"



if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("setup", setup_node)
    graph.add_node("guess", guess_node)
    graph.add_node("hint", hint_node)

    graph.set_entry_point("setup")
    graph.add_edge("setup", "guess")
    graph.add_edge("guess", "hint")
    graph.add_conditional_edges(
        "hint",
        check_func,
        {
            "loop": "guess",
            "exit": END
        }
    )

    app = graph.compile()

    state = AgentState(
        player_name="Kyrylo",
        number=random.randint(1, 20),
        guesses=[],
        attempts=0,
        lower_bound=1,
        higher_bound=20
    )
    result = app.invoke(state)

    print(result)
