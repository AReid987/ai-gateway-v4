---
type: Page
title: AI Gateway v4 Project Brief
description: null
icon: null
createdAt: '2026-01-12T09:16:00.830Z'
creationDate: 2026-01-12 03:16
modificationDate: 2026-01-12 03:16
tags: []
coverImage: null
---

---

# Document 1: Project Brief

**Project Name:** Omni-Flow System (AI Gateway v4)
**Date:** January 12, 2026
**Status:** Draft

## 1. Executive Summary

The **Omni-Flow System** is a local-first, model-agnostic "Meta-Orchestrator" designed to transform disjointed AI coding tools into a unified, self-correcting development workforce.

Current AI coding assistants (like standard Claude-code) suffer from three critical limitations: they are fragile (giving up when tests fail), expensive (relying solely on high-end cloud models), and solitary (locking the main git branch). Omni-Flow addresses these by introducing **Git Worktree isolation** for parallel agent execution, a **Unified Gateway** for cost-optimized routing, and the **"Ralph" Self-Correction Loop** to ensure agents persist through errors until tasks are resolved.

## 2. Problem Statement

- ** fragility & Lack of Persistence:** Standard agents execute a command once and stop. If the code fails or syntax errors occur, the human must intervene. There is no feedback loop for the agent to read its own stderr and fix the mistake.

- **Quota Fragmentation:** Developers have quotas spread across multiple providers (Z.ai, Gemini, OpenRouter) but often hit a bottleneck on a single provider, halting work despite having available capacity elsewhere.

- **Concurrency Locks:** Multiple agents cannot work on the same repository simultaneously without overwriting each other's changes or locking the `main` branch.

- **High Inference Costs:** Simple tasks (like formatting JSON) burn expensive GPT-4/Claude 3.5 credits when they could be handled by local models (Llama 3/Phi-3) or cheaper cloud tiers.

## 3. Solution Overview

Omni-Flow implements a "Layered Intelligence" architecture:

- **The "Body" (Isolation Layer):** A **Git Worktree Manager** that dynamically spawns ephemeral, isolated directories for each task. This allows a "Swarm" of agents to work on different features (Frontend, Backend, Docs) simultaneously without git conflicts.

- **The "Brain" (Cognitive Layer):** The **Ralph Self-Correction Loop** (Plan → Execute → Verify → Fix). Agents act as persistent processes that read terminal output, detect failures, and recursively attempt fixes up to a defined retry limit before asking for help.

- **The "Gateway" (Routing Layer):** A Dockerized **LiteLLM** proxy acting as a universal socket. It aggregates API keys from all providers (OpenAI, Anthropic, Gemini, Mistral) and intelligently routes tasks based on complexity—sending hard logic to "Hive-Architect" (Cloud) and simple tasks to "Hive-Worker" (Local/Edge).

- **The "Memory" (Context Layer):** An **Episodic Memory (ELF)** system using ChromaDB to store "Golden Rules" and successful patterns. Before starting a task, agents query this memory to avoid repeating past mistakes.

## 4. Key Objectives & Success Metrics

- **Autonomy:** Agents should resolve 80% of syntax and runtime errors without human intervention using the Ralph loop.

- **Cost Efficiency:** Reduce inference costs by 60% by routing simple sub-tasks to local LLMs (Ollama/Phi-3) or free-tier endpoints.

- **Throughput:** Enable concurrent execution of at least 3 distinct development tasks (e.g., UI scaffolding, API generation, Unit testing) via the Swarm Manager.

- **Observability:** Achieve 100% visibility into agent thought processes, costs, and traces via Helicone/Portkey integration.

## 5. Scope

- **In Scope:**

- Development of the CLI Orchestrator (`omniflow.py`).

- Implementation of the LiteLLM Docker Gateway.

- Integration of ChromaDB for Episodic Memory.

- Creation of the TUI (Terminal User Interface) for swarm management.

- **Out of Scope:**

- Training foundational models from scratch (we will use fine-tuning or RAG instead).

- Building a proprietary IDE (we rely on standard terminal/TMUX workflows).

---
