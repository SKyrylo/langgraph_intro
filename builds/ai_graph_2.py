from typing import TypedDict, Union, List
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()


class AgentState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]


llm = ChatGroq(model="llama-3.3-70b-versatile")


def process(state: AgentState) -> AgentState:
    """This node will solve the request you input."""

    response = llm.invoke(state['messages'])
    state['messages'].append(AIMessage(content=response.content))
    print(f"AI: {response.content}")
    return state


if __name__ == "__main__":
    graph = StateGraph(AgentState)

    graph.add_node("process", process)

    graph.add_edge(START, "process")
    graph.add_edge("process", END)

    agent = graph.compile()

    conversation_history = []

    user_input = input("Enter your message: ")
    while user_input != 'exit':
        conversation_history.append(HumanMessage(content=user_input))
        state = AgentState(
            messages=conversation_history
        )
        result = agent.invoke(state)

        user_input = input("Enter your message: ")
