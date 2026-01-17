# Step 4: Running Argo Workflows

## Prerequisites

Argo Workflows runs on Kubernetes. You have three options for local development:

### Option 1: Docker Desktop + Kubernetes (Recommended for Mac)

```bash
# 1. Enable Kubernetes in Docker Desktop
# Docker Desktop → Settings → Kubernetes → Enable Kubernetes

# 2. Verify kubectl works
kubectl cluster-info

# 3. Install Argo Workflows
kubectl create namespace argo
kubectl apply -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.5.5/install.yaml

# 4. Wait for Argo to be ready
kubectl -n argo wait --for=condition=Ready pods --all --timeout=300s

# 5. Access Argo UI
kubectl -n argo port-forward deployment/argo-server 2746:2746 &
# Open: https://localhost:2746
```

### Option 2: Minikube

```bash
# 1. Install and start Minikube
brew install minikube
minikube start --memory=4096 --cpus=2

# 2. Install Argo (same as above)
kubectl create namespace argo
kubectl apply -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.5.5/install.yaml
```

### Option 3: Kind (Kubernetes in Docker)

```bash
# 1. Install Kind
brew install kind

# 2. Create cluster
kind create cluster --name argo-learning

# 3. Install Argo (same as above)
kubectl create namespace argo
kubectl apply -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.5.5/install.yaml
```

---

## Install Argo CLI

```bash
# Mac
brew install argo

# Verify
argo version
```

---

## Running Your First Workflow

### Step 1: Submit the Workflow

```bash
# From the project directory
cd langgraph-argo-basics

# Submit the workflow
argo submit -n argo argo_workflow.yaml --watch
```

The `--watch` flag shows real-time progress.

### Step 2: What You'll See

```
Name:                text-processor-xyz123
Namespace:           argo
Status:              Running
Created:             Sat Jan 17 2026 10:30:00

STEP                          TEMPLATE                  STATUS     DURATION
 ● text-processor-xyz123      main-workflow             Running    
 ├─✔ classify-text            classify-text-template    Succeeded  5s
 ├─◷ handle-question          handle-question-template  Running    3s
 └─○ handle-statement         handle-statement-template Skipped    (when clause false)
```

Notice:
- `classify-text` runs first (entry point)
- `handle-question` runs because input ends with "?"
- `handle-statement` is **Skipped** (the `when` clause evaluated to false)

### Step 3: View in Argo UI

```bash
# Port forward if not already running
kubectl -n argo port-forward deployment/argo-server 2746:2746

# Open browser
open https://localhost:2746
```

You'll see a visual DAG of your workflow!

---

## Understanding the Execution Flow

### What Happens When You Submit

```
You run: argo submit argo_workflow.yaml
              │
              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Kubernetes Cluster                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. Argo Controller receives the Workflow YAML                  │
│                                                                 │
│  2. Controller reads entrypoint: "main-workflow"                │
│                                                                 │
│  3. Controller parses the DAG in main-workflow                  │
│     - Identifies tasks and their dependencies                   │
│     - Builds execution plan                                     │
│                                                                 │
│  4. Controller creates Pod for "classify-text"                  │
│     ┌─────────────────────────────────────┐                    │
│     │  Pod: classify-text                 │                    │
│     │  Image: python:3.11-slim            │                    │
│     │  Runs: your Python script           │                    │
│     │  Writes output to /tmp/result.txt   │                    │
│     └─────────────────────────────────────┘                    │
│                       │                                         │
│                       ▼                                         │
│  5. Controller reads output: "question"                         │
│                                                                 │
│  6. Controller evaluates "when" clauses:                        │
│     - handle-question: "question" == "question" → TRUE → RUN    │
│     - handle-statement: "question" == "statement" → FALSE → SKIP│
│                                                                 │
│  7. Controller creates Pod for "handle-question"                │
│     ┌─────────────────────────────────────┐                    │
│     │  Pod: handle-question               │                    │
│     │  Image: python:3.11-slim            │                    │
│     │  Runs: your Python script           │                    │
│     └─────────────────────────────────────┘                    │
│                       │                                         │
│                       ▼                                         │
│  8. Controller creates Pod for "format-output"                  │
│     (after handle-question completes)                           │
│                                                                 │
│  9. Workflow marked as "Succeeded"                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Difference from LangGraph

| Aspect | LangGraph | Argo Workflows |
|--------|-----------|----------------|
| **Execution Unit** | Python function in same process | Separate Kubernetes Pod (container) |
| **State Passing** | Shared dictionary in memory | Parameters/Artifacts via files |
| **When Routing Happens** | `route_by_type()` function called | Controller evaluates `when` clauses |
| **Who Orchestrates** | LangGraph runtime (in-process) | Argo Controller (separate service) |
| **Isolation** | None (same process) | Full (separate containers) |

---

## Useful Argo Commands

```bash
# Submit workflow
argo submit -n argo argo_workflow.yaml

# Submit and watch
argo submit -n argo argo_workflow.yaml --watch

# Submit with different input
argo submit -n argo argo_workflow.yaml -p input-text="This is a statement."

# List workflows
argo list -n argo

# Get workflow details
argo get -n argo <workflow-name>

# View logs
argo logs -n argo <workflow-name>

# View logs for specific step
argo logs -n argo <workflow-name> classify-text

# Delete workflow
argo delete -n argo <workflow-name>

# Delete all workflows
argo delete -n argo --all
```

---

## Try Different Inputs

```bash
# Question (routes to handle-question)
argo submit -n argo argo_workflow.yaml \
  -p input-text="What is the battery life?" \
  --watch

# Statement (routes to handle-statement)
argo submit -n argo argo_workflow.yaml \
  -p input-text="The product arrived yesterday." \
  --watch
```

Watch how the routing changes based on input!

---

## Debugging Failed Workflows

```bash
# Get workflow status
argo get -n argo <workflow-name>

# Get detailed logs
argo logs -n argo <workflow-name> --follow

# Describe the pod that failed
kubectl -n argo describe pod <pod-name>

# Get events
kubectl -n argo get events --sort-by='.lastTimestamp'
```

---

## Cleanup

```bash
# Delete all workflows
argo delete -n argo --all

# Uninstall Argo
kubectl delete -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.5.5/install.yaml

# Delete namespace
kubectl delete namespace argo

# (If using Kind) Delete cluster
kind delete cluster --name argo-learning
```

---

## Next Steps

After running this basic workflow:

1. **Add retry logic** - See how Argo handles failures
2. **Add parallelism** - Process multiple items at once
3. **Add artifacts** - Pass files between steps (like your PDP system does)
4. **Connect to real services** - MongoDB, LLM APIs, etc.

These map directly to what your PDP AI Chat Assistant does in production!
