---
type: Page
title: AI Gateway v4 Architecture Documentation
description: null
icon: null
createdAt: '2026-01-12T10:02:53.950Z'
creationDate: 2026-01-12 04:02
modificationDate: 2026-01-12 04:03
tags: []
coverImage: null
---

# Document 3: Architecture Documentation

**Project Name:** Omni-Flow System
**Date:** January 12, 2026
**Version:** 1.0
**Status:** Approved for Development

## 1. Architectural Overview

The Omni-Flow System is designed as a **"Meta-Orchestrator"** that decouples intelligence from execution. It treats AI models as interchangeable CPU cycles ("Intelligence Units") and development tasks as isolated, parallel processes. The architecture follows a **Local-First, Edge-Fallback** pattern to minimize costs while maximizing autonomy.

### 1.1 High-Level Diagram

```mermaid
graph TD
    User["Human Architect"] -->|"CLI/Voice"| Conductor["The Conductor (Python/Typer)"]

    subgraph "Layer 1: The Brain (Cognition)"
        Conductor -->|"Recall"| Memory["Episodic Memory (ChromaDB)"]
        Conductor -->|"Plan"| RalphLoop["Ralph Self-Correction Loop"]
    end

    subgraph "Layer 2: The Gateway (Network)"
        RalphLoop -->|"Generate"| Socket["Universal Socket Adapter"]
        Socket -->|HTTP/REST| Gateway["LiteLLM Gateway (Docker)"]
        Gateway -->|"Route"| Tier1["Hive-Architect (Claude 3.5/GPT-4o)"]
        Gateway -->|"Route"| Tier2["Hive-Worker (Gemini Flash/Haiku)"]
        Gateway -->|"Route"| Tier3["Edge (Ollama/Phi-3)"]
    end
    subgraph "Layer 3: The Body (Execution)"
        Conductor -->|"Spawn"| Swarm["Swarm Manager"]
        Swarm -->|"Isolate"| WT["Git Worktree Manager"]
        Swarm -->|"Execute"| TMUX["TMUX Orchestrator"]

        TMUX -->|"Agent A"| Pane1[Term: Feat/Login]
        TMUX -->|"Agent B"| Pane2[Term: Feat/API]
        TMUX -->|"Agent C"| Pane3[Term: Test/E2E]
    end
    subgraph "Observability"
        Gateway -->|"Async Log"| Helicone["Helicone/Portkey"]
    end
```

## 2. Component Design

### 2.1 Layer 1: The AI Gateway (Network & Routing)

**Purpose:** Abstracts 100+ LLM providers behind a single OpenAI-compatible interface, handling authentication, logging, and cost optimization.

- **Technology Stack:** Docker, LiteLLM, Redis.

- **Core Component:** `litellm-config.yaml`

- **Virtual Models:**

- `hive-architect`: Routes to high-reasoning models (Claude 3.5 Sonnet, GPT-4o) for planning and debugging.

- `hive-worker`: Routes to high-speed/low-cost models (Gemini 1.5 Flash, Groq/Llama-3) for code generation and mundane tasks.

- **Infinite Router:** Implements a "waterfall" routing strategy. If `provider_a` returns a 429 (Rate Limit), the router automatically retries with `provider_b` without throwing an error to the client.

- **Caching:** Redis stores semantic hashes of prompts. If a similar prompt is seen (e.g., repeating a test run), the result is served from cache ($0 cost).

### 2.2 Layer 2: The Brain (Cognition & Memory)

**Purpose:** Provides context, persistence, and self-correction capabilities to otherwise stateless agents.

- **Component: The Conductor (**`omniflow.py`**)**

- The entry point for the system. It accepts a high-level task (e.g., "Refactor the login page") and consults the `SwarmManager` to determine resource allocation.

- **Component: Episodic Memory (**`memory.py`**)**

- **Storage:** ChromaDB (Local Vector Store).

- **Schema:** Stores structured tuples of `(Task_Description, Code_Snippet, Success_Boolean, Error_Log)`.

- **Retrieval:** Uses RAG (Retrieval-Augmented Generation) to inject "Golden Rules" into the system prompt. Example: If the user previously corrected the agent to "Use Tailwind instead of CSS," this rule is retrieved for all future UI tasks.

- **Component: Ralph Self-Correction Loop**

- **Logic:** `Plan -> Execute -> Verify -> Fix`.

- **Mechanism:** Parses `stderr` from the TMUX pane. If an error is detected, it feeds the error back into the LLM with the prompt: "You encountered this error. Analyze it and generate a fix command." This loops until `max_retries` is reached or the exit code is 0.

### 2.3 Layer 3: The Body (Orchestration & Execution)

**Purpose:** Provides a safe, isolated, and persistent environment for agents to interact with the operating system.

- **Component: Git Worktree Manager (**`worktree_manager.py`**)**

- **Function:** Dynamically creates ephemeral directories (e.g., `.worktrees/agent-ui-fix`) linked to specific git branches.

- **Isolation:** Ensures that Agent A's file modifications never conflict with Agent B's work, even if they are editing the same logical files, as they exist in parallel file system paths.

- **Component: TMUX Orchestrator (**`tmux_orchestrator.py`**)**

- **Function:** Uses `libtmux` to spawn background terminal sessions.

- **Persistence:** Sessions remain alive even if the parent python script crashes. The user can manually attach (`tmux a -t omni-flow`) to debug the agent's environment.

- **Component: Swarm Manager (**`swarm_manager.py`**)**

- **Function:** Orchestrates parallel agents. It receives a list of sub-tasks from the Architect and spins up a corresponding Worktree + TMUX session for each.

### 2.4 Layer 4: The Interface (Universal Socket)

**Purpose:** Standardizes communication between the agent logic and the model providers.

- **Component: Universal Socket Adapter (**`model_client.py`**)**

- **Function:** A Python class that wraps the `litellm` library. It exposes a standardized `generate(messages)` method.

- **Profile Switching:** Allows the agent to dynamically switch profiles (e.g., `client.switch_profile("fast")`) which internally re-routes requests to the appropriate Gateway tier (e.g., changing from GPT-4o to Groq).

## 3. Data Flow Architecture

### 3.1 The "Task Lifecycle" Flow

1. **Ingest:** User submits task: *"Create a dark mode toggle"* via CLI.

2. **Recall:** `EpisodicMemory` queries ChromaDB for "dark mode" or "CSS" related Golden Rules.

3. **Plan:** `Conductor` (using `hive-architect`) breaks task into 2 sub-tasks:

- *Sub-task A:* Update Tailwind config (Infrastructure).

- *Sub-task B:* Create Toggle Component (UI).

1. **Spawn:** `SwarmManager` triggers `GitWorktreeManager` to create two folders:

- `.worktrees/feat-dark-mode-config`

- `.worktrees/feat-dark-mode-ui`

1. **Execute:** `TmuxOrchestrator` launches two parallel sessions. Agents begin coding using `hive-worker` models.

2. **Loop:** Agent A hits a syntax error. `RalphLoop` detects it, reads the error, calls `hive-architect` for a fix, and applies it.

3. **Merge:** Once both agents report success (exit code 0), `SwarmManager` merges branches back to `main` (or a release branch) and cleans up worktrees.

## 4. Deployment & Infrastructure

### 4.1 "Edge-First" Hardware Strategy

To achieve the $0 inference cost target:

- **Primary Node (Gateway + Orchestrator):** MacBook M1/M2 Pro. Runs the Docker Gateway and the primary "Architect" logic.

- **Worker Nodes (Swarm):** Older Intel MacBooks or Linux servers acting as "Hired Guns." They run local inference servers (Ollama) exposed via Tailscale.

### 4.2 Docker Composition

The Gateway stack is deployed via `docker-compose.yml`:

- **Service: `litellm**` (Port 4000) - The Router.

- **Service: `redis**` (Port 6379) - The Cache.

- **Service: `chromadb**` (Port 8000) - The Memory.

---
