# LangGraph vs Argo Workflows: Side-by-Side Comparison

## Concept Mapping

| Concept | LangGraph (Python) | Argo Workflows (YAML) |
|---------|-------------------|----------------------|
| **Entry Point** | `set_entry_point("node")` | `entrypoint: template-name` |
| **Initial State** | `app.invoke(initial_state)` | `arguments.parameters` |
| **Node** | `def my_func(state): ...` | `templates[].script` |
| **Register Node** | `add_node("name", func)` | `templates: - name: ...` |
| **Regular Edge** | `add_edge("A", "B")` | `dependencies: [A]` |
| **Conditional Edge** | `add_conditional_edges()` | `when: "{{...}} == value"` |
| **Routing Function** | `def route(state): return "node"` | N/A (inline `when` clause) |
| **State** | `TypedDict` passed between nodes | Parameters + Artifacts |
| **Output** | `return {"key": value}` | Write to file → `outputs.parameters` |
| **End** | `add_edge("node", END)` | Last task in DAG |

---

## Side-by-Side Code

### 1. Defining a Node

**LangGraph:**
```python
def classify_text(state: WorkflowState) -> dict:
    text = state["input_text"]
    
    if text.strip().endswith("?"):
        text_type = "question"
    else:
        text_type = "statement"
    
    return {"text_type": text_type}
```

**Argo:**
```yaml
- name: classify-text-template
  inputs:
    parameters:
      - name: text
  script:
    image: python:3.11-slim
    command: [python]
    source: |
      text = "{{inputs.parameters.text}}"
      
      if text.strip().endswith("?"):
          text_type = "question"
      else:
          text_type = "statement"
      
      with open("/tmp/result.txt", "w") as f:
          f.write(text_type)
  outputs:
    parameters:
      - name: result
        valueFrom:
          path: /tmp/result.txt
```

---

### 2. Entry Point

**LangGraph:**
```python
workflow.set_entry_point("classify_text")
```

**Argo:**
```yaml
spec:
  entrypoint: main-workflow
```

---

### 3. Conditional Routing

**LangGraph:**
```python
def route_by_type(state):
    if state["text_type"] == "question":
        return "handle_question"
    else:
        return "handle_statement"

workflow.add_conditional_edges(
    "classify_text",
    route_by_type,
    {
        "handle_question": "handle_question",
        "handle_statement": "handle_statement",
    }
)
```

**Argo:**
```yaml
tasks:
  - name: handle-question
    dependencies: [classify-text]
    when: "{{tasks.classify-text.outputs.result}} == question"
    template: handle-question-template

  - name: handle-statement
    dependencies: [classify-text]
    when: "{{tasks.classify-text.outputs.result}} == statement"
    template: handle-statement-template
```

---

### 4. Regular Edge (A → B)

**LangGraph:**
```python
workflow.add_edge("handle_question", "format_output")
```

**Argo:**
```yaml
- name: format-output
  dependencies: [handle-question, handle-statement]
  template: format-output-template
```

---

### 5. Passing Data Between Nodes

**LangGraph:**
```python
# Automatic! State flows through all nodes.
# Each node reads from state and returns updates.
def node_a(state):
    return {"my_data": "value"}

def node_b(state):
    data = state["my_data"]  # Automatically available
```

**Argo:**
```yaml
# Explicit! Must pass outputs as inputs.
tasks:
  - name: node-a
    template: node-a-template
  
  - name: node-b
    template: node-b-template
    dependencies: [node-a]
    arguments:
      parameters:
        - name: my-data
          value: "{{tasks.node-a.outputs.parameters.result}}"
```

---

## Key Differences

| Aspect | LangGraph | Argo Workflows |
|--------|-----------|----------------|
| **Runs on** | Local Python process | Kubernetes cluster |
| **State management** | Automatic (shared dict) | Manual (parameters/artifacts) |
| **Isolation** | Shared memory | Separate containers |
| **Scalability** | Single process | Distributed across nodes |
| **LLM integration** | Native (LangChain ecosystem) | Via containers |
| **Debugging** | Python debugger | K8s logs, Argo UI |
| **Use case** | AI agent workflows | Infrastructure pipelines |

---

## When to Use What?

### Use LangGraph When:
- Building AI agents with multi-step reasoning
- Need tight LLM integration
- Developing locally / rapid iteration
- Steps share significant in-memory state
- Sub-second latency between steps matters

### Use Argo Workflows When:
- Running on Kubernetes
- Steps need different compute resources (GPU, high memory)
- Steps are independent services/containers
- Need audit trails and workflow history
- Building data/ML pipelines at scale

### Use BOTH When:
- LangGraph handles the AI agent logic (inside a container)
- Argo orchestrates when/where that container runs
- Example: Argo triggers a LangGraph agent job daily, retries on failure

---

## Running the Argo Workflow

```bash
# Prerequisites: Kubernetes cluster + Argo installed

# Submit the workflow
argo submit argo_workflow.yaml

# Watch progress
argo watch @latest

# View in UI
argo server
# Open http://localhost:2746
```
