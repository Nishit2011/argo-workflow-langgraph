# LangGraph + Argo Workflows Basics

A minimal learning project to understand workflow orchestration at two levels:
- **LangGraph**: Code-level orchestration (Python)
- **Argo Workflows**: Infrastructure-level orchestration (Kubernetes)

## Quick Start

### 1. Run the LangGraph Example

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the example
python langgraph_basics.py
```

### 2. Expected Output

```
============================================================
🚀 LangGraph Basics - Text Processing Workflow
============================================================

────────────────────────────────────────────────────────────
TEST 1: What is the weather like today?
────────────────────────────────────────────────────────────
📝 Classify Node: 'What is the weather like toda...' → question
🔀 Router: Taking QUESTION path
❓ Question Handler: Processing question
✅ Format Output: Creating final response
...
```

## Key Concepts

### LangGraph Mental Model

```
┌─────────────────────────────────────────────────────────┐
│                    LangGraph                            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   STATE (TypedDict)                                     │
│   ├── Holds all data flowing through workflow           │
│   └── Each node reads/writes to state                   │
│                                                         │
│   NODE (Function)                                       │
│   ├── Takes state as input                              │
│   ├── Returns dict of keys to UPDATE                    │
│   └── Does NOT return entire state                      │
│                                                         │
│   EDGE (Connection)                                     │
│   ├── Regular: Always goes A → B                        │
│   └── Conditional: Uses function to decide path         │
│                                                         │
│   GRAPH (Workflow)                                      │
│   ├── add_node() - Register functions                   │
│   ├── add_edge() - Connect nodes                        │
│   ├── add_conditional_edges() - Branching logic         │
│   └── compile() - Build runnable                        │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Argo Workflows Mental Model

```
┌─────────────────────────────────────────────────────────┐
│                 Argo Workflows                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   WORKFLOW (YAML file)                                  │
│   ├── Defines entire pipeline                           │
│   └── Submitted to Kubernetes                           │
│                                                         │
│   TEMPLATE (Reusable step)                              │
│   ├── container: Run a Docker image                     │
│   ├── script: Run inline code                           │
│   └── dag/steps: Orchestrate other templates            │
│                                                         │
│   DAG (Directed Acyclic Graph)                          │
│   ├── Define task dependencies                          │
│   └── Parallel execution when possible                  │
│                                                         │
│   ARTIFACTS (Files between steps)                       │
│   ├── inputs: Files this step needs                     │
│   └── outputs: Files this step produces                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## When to Use What?

| Use Case | LangGraph | Argo Workflows |
|----------|-----------|----------------|
| AI agent multi-step reasoning | ✅ Perfect | ❌ Overkill |
| LLM chains with branching | ✅ Perfect | ❌ Overkill |
| ML training pipelines | ❌ Not designed for | ✅ Perfect |
| Data ETL jobs | ❌ Not designed for | ✅ Perfect |
| Microservice orchestration | ❌ Not designed for | ✅ Perfect |
| Local development | ✅ Easy | ⚠️ Needs K8s |
| Production at scale | ⚠️ Limited | ✅ Perfect |

## Project Structure

```
langgraph-argo-basics/
├── langgraph_basics.py   # LangGraph example (run this first!)
├── argo_workflow.yaml    # Equivalent Argo Workflow (Step 3)
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Next Steps

After running `langgraph_basics.py`:

1. **Step 3**: We'll create `argo_workflow.yaml` showing the same logic
2. **Step 4**: Compare the two approaches side-by-side
3. **Step 5**: Discuss when to use each (or both together!)
