"""
LangGraph Basics - A Simple Text Processing Workflow
=====================================================

This example teaches you the fundamental concepts of LangGraph:
1. State - The data that flows through your workflow
2. Nodes - Functions that process/transform the state
3. Edges - Connections between nodes (can be conditional)
4. Graph - The complete workflow definition

WORKFLOW WE'RE BUILDING:
========================

    [START]
       │
       ▼
  [classify_text]  ← Determines if text is a "question" or "statement"
       │
       ▼
  [route_by_type]  ← Conditional edge: routes based on classification
       │
       ├──────────────────┐
       ▼                  ▼
 [handle_question]   [handle_statement]
       │                  │
       └────────┬─────────┘
                ▼
         [format_output]
                │
                ▼
             [END]

"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# =============================================================================
# STEP 1: DEFINE THE STATE
# =============================================================================
# State is a TypedDict that holds all data flowing through the workflow.
# Each node can read from and write to this state.

class WorkflowState(TypedDict):
    """
    The state that flows through our workflow.
    
    Think of this as a "bag of data" that each node can:
    - Read from (to get input)
    - Write to (to pass output to the next node)
    """
    # Input
    input_text: str
    
    # Intermediate values (set by nodes as they process)
    text_type: str          # "question" or "statement"
    processed_result: str   # Result from processing
    
    # Output
    final_output: str


# =============================================================================
# STEP 2: DEFINE THE NODES (Functions)
# =============================================================================
# Each node is a function that:
# - Takes the current state as input
# - Returns a dict with the state keys to UPDATE (not the whole state)

def classify_text(state: WorkflowState) -> dict:
    """
    NODE 1: Classify the input text as a question or statement.
    
    In a real app, you might use an LLM here. We'll keep it simple.
    """
    text = state["input_text"]
    
    # Simple classification logic
    if text.strip().endswith("?"):
        text_type = "question"
    else:
        text_type = "statement"
    
    print(f"📝 Classify Node: '{text[:30]}...' → {text_type}")
    
    # Return ONLY the keys we want to update
    return {"text_type": text_type}


def handle_question(state: WorkflowState) -> dict:
    """
    NODE 2A: Process questions.
    
    This node only runs if text_type == "question"
    """
    text = state["input_text"]
    
    # Simple processing - in real app, might query a knowledge base
    result = f"🔍 I received your question: '{text}' - Let me think about that..."
    
    print(f"❓ Question Handler: Processing question")
    
    return {"processed_result": result}


def handle_statement(state: WorkflowState) -> dict:
    """
    NODE 2B: Process statements.
    
    This node only runs if text_type == "statement"
    """
    text = state["input_text"]
    
    # Simple processing - in real app, might extract key info
    word_count = len(text.split())
    result = f"📄 Received your statement ({word_count} words). Key point noted!"
    
    print(f"📋 Statement Handler: Processing statement")
    
    return {"processed_result": result}


def format_output(state: WorkflowState) -> dict:
    """
    NODE 3: Format the final output.
    
    This node runs after either handle_question or handle_statement.
    It combines everything into the final output.
    """
    result = state["processed_result"]
    text_type = state["text_type"]
    
    final = f"""
╔══════════════════════════════════════════╗
║          WORKFLOW COMPLETE               ║
╠══════════════════════════════════════════╣
║ Input Type: {text_type:<28} ║
║ Result: {result[:30]:<32} ║
╚══════════════════════════════════════════╝
"""
    
    print(f"✅ Format Output: Creating final response")
    
    return {"final_output": final}


# =============================================================================
# STEP 3: DEFINE THE ROUTING FUNCTION
# =============================================================================
# This function determines which path to take based on state

def route_by_type(state: WorkflowState) -> Literal["handle_question", "handle_statement"]:
    """
    CONDITIONAL EDGE: Decides which node to go to next.
    
    Returns the NAME of the next node to execute.
    """
    if state["text_type"] == "question":
        print(f"🔀 Router: Taking QUESTION path")
        return "handle_question"
    else:
        print(f"🔀 Router: Taking STATEMENT path")
        return "handle_statement"


# =============================================================================
# STEP 4: BUILD THE GRAPH
# =============================================================================

def build_workflow():
    """
    Construct the LangGraph workflow.
    
    This is where we:
    1. Create the graph with our state schema
    2. Add all nodes
    3. Add edges (connections between nodes)
    4. Set the entry point
    5. Compile into a runnable
    """
    
    # Create graph with our state type
    workflow = StateGraph(WorkflowState)
    
    # Add nodes (name → function)
    workflow.add_node("classify_text", classify_text)
    workflow.add_node("handle_question", handle_question)
    workflow.add_node("handle_statement", handle_statement)
    workflow.add_node("format_output", format_output)
    
    # Set the entry point (first node to run)
    workflow.set_entry_point("classify_text")
    
    # Add CONDITIONAL edge from classify_text
    # This uses our routing function to decide the next node
    workflow.add_conditional_edges(
        "classify_text",      # From this node
        route_by_type,        # Use this function to decide
        {
            # Map return values to node names
            "handle_question": "handle_question",
            "handle_statement": "handle_statement",
        }
    )
    
    # Add regular edges (both handlers go to format_output)
    workflow.add_edge("handle_question", "format_output")
    workflow.add_edge("handle_statement", "format_output")
    
    # Add edge to END
    workflow.add_edge("format_output", END)
    
    # Compile the graph into a runnable
    return workflow.compile()


# =============================================================================
# STEP 5: RUN THE WORKFLOW
# =============================================================================

def main():
    """Run the workflow with example inputs."""
    
    print("=" * 60)
    print("🚀 LangGraph Basics - Text Processing Workflow")
    print("=" * 60)
    
    # Build the workflow
    app = build_workflow()
    
    # Test inputs
    test_inputs = [
        "What is the weather like today?",
        "The project deadline is next Friday.",
        "How do I learn LangGraph effectively?",
    ]
    
    for i, text in enumerate(test_inputs, 1):
        print(f"\n{'─' * 60}")
        print(f"TEST {i}: {text}")
        print("─" * 60)
        
        # Create initial state
        initial_state = {
            "input_text": text,
            "text_type": "",
            "processed_result": "",
            "final_output": "",
        }
        
        # Run the workflow
        # invoke() runs the entire graph and returns the final state
        result = app.invoke(initial_state)
        
        # Print result
        print(result["final_output"])
    
    print("\n" + "=" * 60)
    print("✨ All tests complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
