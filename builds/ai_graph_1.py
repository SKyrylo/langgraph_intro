from typing import TypedDict, List
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()


class AgentState(TypedDict):
    messages: List[HumanMessage]


llm = ChatGroq(model="llama-3.3-70b-versatile")


def process(state: AgentState) -> AgentState:
    """"""
    response = llm.invoke(state['messages'])
    print(f'AI: {response.content}')
    return state


if __name__ == "__main__":
    graph = StateGraph(AgentState)
    
    graph.add_node("process", process)

    graph.add_edge(START, "process")
    graph.add_edge("process", END)

    agent = graph.compile()

    user_input = input("Enter your message: ")
    while user_input != "exit":
        state = AgentState(
            messages=[HumanMessage(content=user_input)]
        )
        result = agent.invoke(state)
        user_input = input("Enter your message: ")

