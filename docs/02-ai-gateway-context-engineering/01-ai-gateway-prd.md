---
type: Page
title: AI Gateway v4 PRD
description: null
icon: null
createdAt: '2026-01-12T09:18:19.512Z'
creationDate: 2026-01-12 03:18
modificationDate: 2026-01-12 03:20
tags: []
coverImage: null
---

# Document 2: Product Requirements Document (PRD)

**Project Name:** Omni-Flow System
**Date:** January 12, 2026
**Version:** 1.0
**Status:** Approved for Development

## 1. Introduction

The Omni-Flow System is an autonomous development environment that decouples AI agents from specific providers and specific git branches. It enables a "Swarm" of self-correcting agents to work in parallel on a single repository without conflict, governed by a centralized routing gateway and episodic memory.

## 2. User Personas

### 2.1 The Architect (Human)

- **Role:** High-level strategy and code review.

- **Needs:** To offload mundane implementation tasks (scaffolding, refactoring, unit tests) without having to manually fix every syntax error the AI makes.

- **Pain Point:** "I spend more time debugging the AI's code than it would take to write it myself."

### 2.2 The Conductor (System Agent)

- **Role:** Orchestration and resource allocation.

- **Responsibilities:** breaking down high-level prompts (e.g., "Build a login page") into sub-tasks, spinning up worktrees, and assigning "Specialist" agents.

- **Behavior:** Acts as the interface between the Human and the Swarm.

### 2.3 The Specialist (Worker Agent)

- **Role:** Single-task execution (e.g., "Frontend Agent", "Backend Agent", "QA Agent").

- **Behavior:** Runs inside a dedicated TMUX session, confined to a specific Git Worktree. It does not stop until its specific test suite passes.

## 3. Functional Requirements

### 3.1 The "Ralph" Self-Correction Loop (Core Logic)

- **FR-01.1 Persistence:** Agents must execute within a `Plan -> Execute -> Verify -> Fix` loop. If a command fails (non-zero exit code or stderr output), the agent must autonomously analyze the error and retry without human prompting.

- **FR-01.2 Retry Limit:** The system must support a configurable `max_retries` (default: 5) to prevent infinite loops and cost overruns.

- **FR-01.3 Tooling:** Agents must have access to standard CLI tools: `read_file`, `write_file`, `run_command` (shell), and `run_test`.

### 3.2 Fractal Workspaces (Git Worktree Manager)

- **FR-02.1 Isolation:** The system must use `git worktree add` to create ephemeral directories (e.g., `.worktrees/task-123`) for every active agent.

- **FR-02.2 Safety:** Agents are strictly prohibited from modifying the root directory or the `main` branch directly. All work must occur on feature branches linked to their worktree.

- **FR-02.3 Cleanup:** Upon task completion (and successful merge), the system must automatically remove the worktree and prune the git branch.

### 3.3 The Unified AI Gateway (Routing & Quotas)

- **FR-03.1 Universal Socket:** The system must expose a single HTTP endpoint (e.g., `http://localhost:4000/v1`) that mimics the OpenAI API, allowing any tool (LangChain, Claude-code, cURL) to connect transparently.

- **FR-03.2 Capability Tiering:** The Router must support "Virtual Models":

- `hive-architect` → Routes to High-IQ models (Claude 3.5 Sonnet, GPT-4o).

- `hive-worker` → Routes to Cost-Efficient models (Gemini Flash, Haiku, Local Llama 3).

- **FR-03.3 Infinite Rotation:** The Gateway must detect rate limit errors (HTTP 429) and automatically failover to the next provider in the tier (e.g., Z.ai → Gemini → OpenRouter) to maintain 100% uptime.

### 3.4 Episodic Memory (ELF)

- **FR-04.1 Retrieval:** Before generating a plan, the Conductor must query ChromaDB for "Golden Rules" derived from previous similar tasks (e.g., "Recall: Use `poetry` instead of `pip` for this repo").

- **FR-04.2 Learning:** Upon successful task completion, the agent must generate a summary of "Lessons Learned" and embed them into the vector store for future retrieval.

### 3.5 Swarm Management

- **FR-05.1 Parallel Execution:** The `SwarmManager` must be capable of spinning up at least 3 concurrent agents (e.g., UI, API, DB) in separate TMUX windows/worktrees simultaneously.

- **FR-05.2 Live Monitoring:** The system must provide a real-time TUI (Terminal User Interface) showing the status (`PLANNING`, `EXECUTING`, `ERROR`, `SUCCESS`) of all active agents.

## 4. Non-Functional Requirements

### 4.1 Cost Efficiency ($0 Inference Target)

- The system should default to "Edge-First" execution. It must attempt to solve tasks using local models (Ollama/Phi-3 on M1/Intel chips) or free-tier APIs before escalating to paid cloud models.

### 4.2 Observability

- All LLM input/output traces, costs, and latency metrics must be logged asynchronously to an observability platform (Helicone or Portkey) for audit and debugging purposes.

### 4.3 Portability

- The entire stack (Gateway + Orchestrator) must run via Docker Compose, requiring only `docker` and `python` as pre-requisites on the host machine.

## 5. Success Metrics

- **Resolution Rate:** >80% of tasks defined by the Architect are completed and pass tests without manual intervention.

- **Quota Utilization:** 100% utilization of free-tier quotas (Z.ai, Gemini, etc.) before spending >$1.00 on paid inference.

- **Safety:** 0 incidents of agents accidentally deleting files outside their designated worktree.

---
