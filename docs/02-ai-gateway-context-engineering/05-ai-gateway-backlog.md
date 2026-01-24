---
type: Page
title: AI Gateway v4 Backlog
description: null
icon: null
createdAt: '2026-01-12T10:49:49.718Z'
creationDate: 2026-01-12 04:49
modificationDate: 2026-01-12 04:51
tags: []
coverImage: null
---

# Document 6: Backlog with Epics and Stories

**Project Name:** Omni-Flow System
**Date:** January 12, 2026
**Version:** 1.0
**Status:** Approved for Development

## Epic 1: The Foundation (Gateway & Routing)

**Goal:** Establish the centralized, model-agnostic control plane that manages authentication, quotas, and routing logic for all agents.

- **Story 1.1: Dockerize LiteLLM Gateway**

- **As a:** Developer

- **I want to:** Run a local Docker container that exposes an OpenAI-compatible API on port 4000

- **So that:** My agents can connect to a single stable endpoint regardless of the backend provider.

- **Acceptance Criteria:**

- `docker-compose.yml` includes `litellm` and `redis` services.

- Container starts successfully and responds to `curl http://localhost:4000/v1/models`.

- API keys are injected via `.env` file, not hardcoded.

- **Story 1.2: Implement Capability Tiering (Virtual Models)**

- **As a:** Conductor

- **I want to:** Request specific "virtual models" like `hive-architect` or `hive-worker`

- **So that:** I don't have to hardcode specific model versions (e.g., `gpt-4-0125`) in my code.

- **Acceptance Criteria:**

- `litellm-config.yaml` defines `hive-architect` mapping to Claude 3.5 Sonnet / GPT-4o.

- `litellm-config.yaml` defines `hive-worker` mapping to Gemini Flash / Haiku.

- Routing logic sends requests to the correct upstream provider based on the model name.

- **Story 1.3: Configure Infinite Router (Failover)**

- **As a:** System Administrator

- **I want to:** Automatically reroute requests if a provider returns a 429 (Rate Limit) error

- **So that:** The swarm never crashes due to API exhaustion.

- **Acceptance Criteria:**

- Router configured to fallback: `Z.ai` -> `Gemini` -> `OpenRouter`.

- System logs a warning upon failover but returns a successful 200 OK to the agent.

- Simulated 429 error triggers the fallback path.

## Epic 2: The Body (Orchestration & Isolation)

**Goal:** Create the physical environment where agents can execute code safely and in parallel.

- **Story 2.1: Build GitWorktreeManager**

- **As a:** Swarm Manager

- **I want to:** Dynamically create isolated git worktrees for specific task IDs

- **So that:** Multiple agents can edit the codebase simultaneously without file locking conflicts.

- **Acceptance Criteria:**

- `worktree_manager.py` implements `create_worktree(task_id)`.

- Created worktree is linked to a new feature branch `feat/{task_id}`.

- `remove_worktree(task_id)` cleanly deletes the directory and prunes the worktree metadata.

- **Story 2.2: Implement TMUX Orchestrator**

- **As a:** Developer

- **I want to:** Spawn persistent TMUX sessions programmatically via Python

- **So that:** I can attach to an agent's terminal to debug it if it gets stuck.

- **Acceptance Criteria:**

- `tmux_orchestrator.py` uses `libtmux` to create sessions named `omni-flow`.

- System can send shell commands (`send_keys`) and read output (`capture_pane`).

- Sessions persist even if the main Python script is terminated.

- **Story 2.3: Create Universal Socket Adapter**

- **As a:** Agent Developer

- **I want to:** Use a standardized Python class `UniversalModelClient` for all LLM calls

- **So that:** I can switch between Cloud and Local (Ollama) profiles with a single config change.

- **Acceptance Criteria:**

- `model_client.py` wraps `litellm.completion`.

- Client supports `switch_profile("local")` to route requests to `http://localhost:11434`.

- Client handles connection errors gracefully.

## Epic 3: The Brain (Cognition & Memory)

**Goal:** Endow agents with the ability to learn from the past and correct their own mistakes.

- **Story 3.1: Integrate Episodic Memory (ELF)**

- **As a:** Conductor

- **I want to:** Query a vector database for similar past tasks before starting a new one

- **So that:** I can inject "Golden Rules" (lessons learned) into the agent's system prompt.

- **Acceptance Criteria:**

- `EpisodicMemory` class initializes `chromadb` client.

- `retrieve(query)` returns top-3 relevant past executions.

- `memorize(task, result)` saves the successful code snippet and summary.

- **Story 3.2: Implement The "Ralph" Loop**

- **As a:** Worker Agent

- **I want to:** Automatically analyze my own stderr output when a command fails

- **So that:** I can attempt to fix syntax errors or missing dependencies without human help.

- **Acceptance Criteria:**

- Agent loop implements `Plan -> Execute -> Verify -> Fix` logic.

- If exit code != 0, the error is fed back to the LLM with a "Fix this" prompt.

- Loop terminates after `MAX_RETRIES` (default: 5) or success.

## Epic 4: The Swarm (Multi-Agent Coordination)

**Goal:** Scale from a single agent to a team of parallel workers.

- **Story 4.1: Develop Swarm Manager**

- **As a:** User

- **I want to:** Input a high-level objective and have the system spawn multiple specialist agents

- **So that:** Complex features (Frontend + Backend + DB) are built in parallel.

- **Acceptance Criteria:**

- `SwarmManager` parses the "Plan" and identifies required roles.

- Manager spawns unique Worktrees and TMUX windows for each role.

- Manager tracks the status of all active agents.

- **Story 4.2: Build the TUI Dashboard**

- **As a:** User

- **I want to:** View a real-time terminal dashboard showing active agents and their logs

- **So that:** I know what the swarm is doing without reading raw log files.

- **Acceptance Criteria:**

- UI built with `Rich` library displays a split-screen layout.

- "Panic Button" (Ctrl+C) kills all active swarms and cleans up worktrees.

## Epic 5: Observability & Cost Control

**Goal:** Ensure the system is transparent and financially sustainable.

- **Story 5.1: Integrate Helicone/Portkey**

- **As a:** Project Lead

- **I want to:** See a trace of every prompt sent by every agent

- **So that:** I can audit the "Thought Process" and identify why an agent failed.

- **Acceptance Criteria:**

- Gateway sends async logs to Helicone/Portkey API.

- Traces are tagged with `agent_id` and `task_id`.

- **Story 5.2: Implement Edge-First Routing**

- **As a:** CFO

- **I want to:** Route simple tasks to local models or free tiers by default

- **So that:** We achieve the "$0 Inference" goal for routine work.

- **Acceptance Criteria:**

- Router defaults to `ollama/phi-3` or `gemini-flash` for high-volume, low-complexity prompts.

- Only specific "Reasoning" keywords trigger an escalation to `claude-3-5-sonnet`.

