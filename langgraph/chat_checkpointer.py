import os
from dotenv import load_dotenv
load_dotenv()

from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START , END
from langchain.chat_models import init_chat_model

from langgraph.checkpoint.mongodb import MongoDBSaver

llm = init_chat_model("google_genai:gemini-3.1-flash-lite")

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME")

class State(TypedDict):
    messages: Annotated[list, add_messages ]

def chatbot(state: State):
    response = llm.invoke(state.get("messages"))
    return {
        "messages": [response]
    }



graph_builder = StateGraph(State)

graph_builder.add_node("chatbot",chatbot)

# Flow => (start) -> chatbot node-> (end)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# graph = graph_builder.compile() 


with MongoDBSaver.from_conn_string(MONGODB_URI, DB_NAME) as checkpointer:
    graph_with_checkpointer = graph_builder.compile(checkpointer=checkpointer)

    config = {
        "configurable" :{
            "thread_id" : "ankit"
        }
    }

    user_query = input(str("Ask Something: "))

    for chunk in graph_with_checkpointer.stream(
        State({"messages":user_query}),
        config,
        stream_mode="values"
    ):
        chunk["messages"][-1].pretty_print()


# updated_state= graph.invoke(State({"messages" : ["Hi, i am ankit raj"]}))

# print(f"\n\nUpdated state:-> {updated_state}" )