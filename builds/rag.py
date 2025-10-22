from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage, ToolMessage
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os
from dotenv import load_dotenv

load_dotenv()
current_file_path = os.path.abspath(__file__)
os.chdir(os.path.dirname(current_file_path))

llm = ChatGroq(
    model='llama-3.3-70b-versatile',
    temperature=0
)

embeddings = HuggingFaceEmbeddings(
    model='ibm-granite/granite-embedding-english-r2'
)

pdf_path = "Stock_Market_Performance_2024.pdf"

if not os.path.exists(pdf_path):
    raise FileNotFoundError(f"File {pdf_path} could not be found!")

pdf_loader = PyPDFLoader(pdf_path)

try:
    pages = pdf_loader.load()
    print(f"PDF Loader has loaded {len(pages)} pages!")
except Exception as e:
    print(f"ERROR! {e}")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

pages_split = text_splitter.split_documents(pages)

persist_directory = r"C:\Users\gi037\Desktop\project_dir\langGraph_intro\builds\chroma_db"
collection_name = "stock_market"

if not os.path.exists(persist_directory):
    os.makedirs(persist_directory, exist_ok=True)


try:
    vectorstore = Chroma.from_documents(
        documents=pages_split,
        embedding=embeddings,
        persist_directory=persist_directory,
        collection_name=collection_name
    )
    print(f"Created ChromaDB vectorstore!")
except Exception as e:
    print(f"Error setting up chromadb: {e}")


retriever = vectorstore.as_retriever(
    search_type='similarity',
    search_kwargs={"k": 5}
)

@tool
def retriever_tool(query: str) -> str:
    """This tool searches and returns the information from the Stock Market Performance 2024 document"""

    docs = retriever.invoke(query)

    if not docs:
        return "I found no releveant information in the Stock Market Performance 2024 document..."

    results = []
    for i, doc in enumerate(docs):
        results.append(f"Document {i+1}:\n{doc.page_content}")
    
    return "\n\n".join(results)


tools = [retriever_tool]

llm = llm.bind_tools(tools)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


def should_continue(state: AgentState):
    """Check if the last message contains tool calls"""

    result = state['messages'][-1]
    return hasattr(result, 'tool_calls') and len(result.tool_calls) > 0


system_prompt = """
You are an intelligent AI assistant who answers questions about Stock Market Performance in 2024 based on the PDF document loaded into your knowledge base.
Use the retriever tool available to answer questions about the stock market performance data. You can make multiple calls if needed.
If you need to look up some information before asking a follow up question, you are allowed to do that!
Please always cite the specific parts of the documents you use in your answers.
"""

tools_dict = {our_tool.name: our_tool for our_tool in tools}


def call_llm(state: AgentState):
    """Function to call the llm with the current state"""

    messages = list(state['messages'])
    messages = [SystemMessage(content=system_prompt)] + messages
    message = llm.invoke(messages)
    return {"messages": [message]}


def take_action(state: AgentState):
    """Execute tool calls from the llm's response"""

    tool_calls = state['messages'][-1].tool_calls
    results = []
    for t in tool_calls:
        print(f"Calling Tool: {t['name']} with query: {t['args'].get("query", "No query provided")}")

        if not t['name'] in tools_dict:
            print(f"\nTool: {t['name']} does not exist")
            result = "Incorrect Tool name, please specify an existing Tool name."
        else:
            result = tools_dict[t['name']].invoke(t['args'].get('query', ''))
            print(f'Result length: {len(str(result))}')
        
        results.append(ToolMessage(tool_call_id=t['id'], name=t['name'], content=str(result)))
    
    print(f"Tool execution complete! Back to the model...")
    return {"messages": results}


graph = StateGraph(AgentState)

graph.add_node("llm", call_llm)
graph.add_node("retriever_agent", take_action)
graph.set_entry_point("llm")

graph.add_conditional_edges(
    "llm",
    should_continue,
    {
        True: "retriever_agent",
        False: END
    }
)
graph.add_edge("retriever_agent", "llm")

rag_agent = graph.compile()

def running_agent():
    print("\n===== RAG AGENT =====")

    while True:
        user_input = input("\nEnter your query: ")
        if user_input.lower() in ['exit', 'quit']:
            break

        messages = [HumanMessage(content=user_input)]

        result = rag_agent.invoke({"messages": messages})

        print("\n===== ANSWER =====")
        print({result['messages'][-1].content})


if __name__ == "__main__":
    running_agent()
