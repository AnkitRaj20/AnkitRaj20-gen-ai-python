from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START , END

class State(TypedDict):
    messages: Annotated[list, add_messages ]

def chatbot(state: State):
    print(f"\n\chatbot state:-> {state}" )
    return {
        "messages": ["Hii, This is a message from chatbot node"]
    }


def sample_node(state:State):
    print(f"\n\sample_node state:-> {state}" )
    return {
        "messages" : ["This is a message from sample node"]
    }

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot",chatbot)
graph_builder.add_node("sample", sample_node)

# Flow => (start) -> chatbot node -> sample node -> (end)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", "sample")
graph_builder.add_edge("sample", END)

graph = graph_builder.compile()


updated_state= graph.invoke(State({"messages" : ["Hi, i am ankit raj"]}))

print(f"\n\nUpdated state:-> {updated_state}" )