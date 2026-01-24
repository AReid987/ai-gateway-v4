---
type: Page
title: AI Gateway v4 Frontend Architecture Documentation
description: null
icon: null
createdAt: '2026-01-12T10:46:41.876Z'
creationDate: 2026-01-12 04:46
modificationDate: 2026-01-12 04:47
tags: []
coverImage: null
---

# Document 5: Frontend Architecture

**Project Name:** Omni-Flow System
**Date:** January 12, 2026
**Version:** 1.0
**Status:** Approved for Development

## 1. Executive Summary

The "Frontend" of the Omni-Flow system is bifurcated into two distinct experiences:

1. **The Human Frontend (The Commander):** A high-performance Terminal User Interface (TUI) that provides real-time situational awareness of the agent swarm.

2. **The Agent Frontend (The Perceiver):** A synthesized view of the digital world (codebases, browser DOMs) optimized for LLM token efficiency and reasoning.

## 2. The Human Frontend: TUI Architecture

### 2.1 Technology Stack

- **Language:** Python 3.11+

- **Rendering Engine:** `Rich` (for text formatting, panels, tables).

- **Event Loop:** `asyncio` (for non-blocking updates).

- **State Management:** `Typer` (CLI arguments) + Local State Object (Singleton).

### 2.2 Component Hierarchy

The TUI is composed of three vertical layers rendered to the standard output buffer:

#### Layer 1: The Status Header (Global State)

- **Ref:** `StatusPanel(Layout)`

- **Data Sources:**

- `GatewayClient.get_costs()`: Pulls session spend from LiteLLM.

- `SwarmManager.active_agents()`: Count of running processes.

- **Refresh Rate:** 1000ms.

#### Layer 2: The Swarm Grid (Multiplexed View)

- **Ref:** `AgentGrid(Layout)`

- **Design Pattern:** A dynamic grid that resizes based on `active_agents`.

- 1 Agent: Full width.

- 2 Agents: Split Vertical (50/50).

- 3+ Agents: 2x2 Grid.

- **Live Streams:** Each cell hooks into the `stdout` pipe of the corresponding TMUX pane.

- *Implementation:* `tail -f /tmp/omni-agent-{id}.log | py-rich-formatter`.

#### Layer 3: The Command Input (Intervention)

- **Ref:** `CommandBar(Prompt)`

- **Behavior:** asynchronous input. Typing does not block the log streams above.

- **Commands:**

- `/attach <agent_id>`: Suspends TUI, foregrounds the TMUX pane.

- `/kill <agent_id>`: Sends `SIGKILL` to the specific worktree process.

- `/dump`: Exports current session logs to `session-timestamp.json`.

## 3. The Agent Frontend: "Perception" Architecture

Unlike humans who perceive pixels, Agents perceive text streams. The "Frontend" for an Agent is the specific format in which the world is presented to its context window.

### 3.1 The Code Perception Engine

- **Problem:** Sending an entire repository to the LLM context window is prohibitively expensive and confusing.

- **Solution:** The `FileBuffer` Interface.

- **UX Elements for Agents:**

- **The Tree View:** `ls -R` is formatted as a compact JSON tree, not raw text, to help the agent understand structure with fewer tokens.

- **The File Window:** Agents interact with files via a "Window" tool: `read_file(path, start_line=10, end_line=50)`.

- **Design Rationale:** This forces the agent to scroll, ensuring it processes code in logical chunks rather than hallucinating over a massive file dump.

### 3.2 The Web Perception Engine (Browser)

- **Context:** For tasks requiring web interaction (e.g., "Login to Clerk").

- **Driver:** Playwright (Headless).

- **The Viewport:**

- **Raw HTML:** ❌ Too noisy (CSS, Scripts, SVGs).

- **Pruned DOM:** ✅ The system parses the HTML and returns a simplified XML tree containing only interactive elements (`<input>`, `<button>`, `<a>`) and their computed ARIA labels.

- **Coordinate Mapping:** Each element is tagged with a unique ID (e.g., `[42]`). The agent clicks by outputting `click(42)` rather than trying to guess x/y coordinates.

## 4. The Dashboard Frontend (Observability)

The system delegates historical analysis to the existing Helicone/Portkey web UI.

### 4.1 Integration Points

- **Trace Headers:** Every request sent from the TUI includes headers:

- `Helicone-Property-Agent: "Agent-Frontend-01"`

- `Helicone-Property-Task: "Refactor-Auth"`

- **Visualization:**

- The Web Dashboard renders these headers into "User Sessions," allowing the human architect to replay the entire "thought process" of the swarm asynchronously.

## 5. Security & Safety Mechanisms

- **Read-Only Mode:** The TUI defaults to "Safety Mode" where agents must request permission (via a pop-up in the Command Input) before deleting files or pushing to git.

- **The "Air Gap":** The TUI can be launched with `--network=offline`, forcing the `UniversalSocketAdapter` to route *only* to local Ollama endpoints, ensuring code never leaves the machine.

---

