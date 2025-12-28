from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

class State(TypedDict):
    input: str
    user_feedback: str

def step_1(state:State)->None:
    print("Step 1")

def human_feedback(state:State)->None:
    print("Human feedback")

def step_3(state:State)->None:
    print("Step 3")

def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.

builder = StateGraph(State)
builder.add_node("Step_1",step_1)
builder.add_node("human_feedback",human_feedback)
builder.add_node("Step_3",step_3)
builder.add_edge(START, "Step_1")
builder.add_edge("Step_1", "human_feedback")
builder.add_edge("human_feedback", "Step_3")
builder.add_edge("Step_3", END)

conn = sqlite3.connect("checkpoints.sqlite", check_same_thread=False) #"checkpoints.sqlite" means connect locally
memory = SqliteSaver(conn)#MemorySaver()


graph = builder.compile(checkpointer=memory,interrupt_before=["human_feedback"])
graph.get_graph().draw_mermaid_png(output_file_path="graph.png")


if __name__ == '__main__':
    print_hi('PyCharm')
    thread = {"configurable":{"thread_id":"1"}}
    initial_input = {"input":"Hello World"}
    for event in graph.stream(initial_input, thread, stream_mode="values"):
        print(event)
    print(graph.get_state(thread).next)
    user_input = input("Tell me how you want to update the state: ")
    graph.update_state(thread, {"user_feedback": user_input}, as_node="human_feedback")
    print("--State after update--")
    print(graph.get_state(thread))

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
