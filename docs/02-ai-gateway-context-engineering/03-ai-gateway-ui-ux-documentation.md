---
type: Page
title: AI Gateway v4 UI/UX Documentation
description: null
icon: null
createdAt: '2026-01-12T10:13:46.250Z'
creationDate: 2026-01-12 04:13
modificationDate: 2026-01-12 04:14
tags: []
coverImage: null
---

# Document 4: UI/UX Documentation

**Project Name:** Omni-Flow System
**Date:** January 12, 2026
**Version:** 1.0
**Status:** Approved for Development

## 1. Design Philosophy: "The Cockpit"

The Omni-Flow user interface is designed for power users who live in the terminal. The core philosophy is **"Transparency over Magic."** Instead of hiding the AI's actions behind a chat bubble, we visualize the entire cognitive process—from planning to execution to error correction—in real-time.

The UI consists of two distinct layers:

1. **The Tactical Layer (CLI/TUI):** A real-time, text-based command center for managing the active swarm.

2. **The Strategic Layer (Web Dashboard):** A browser-based observability suite (Helicone/Portkey) for auditing costs, traces, and latency.

## 2. The Tactical Interface (CLI/TUI)

### 2.1 The "God Mode" Dashboard

Upon running `python omniflow.py "Task Name"`, the terminal takes over the screen using the `Rich` library to render a split-view dashboard.

**Visual Layout:**

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│  OMNI-FLOW ORCHESTRATOR v4.0                       [Status: ACTIVE] 🟢       │
├──────────────────────────────────────────────────────────────────────────────┤
│  🎯 Objective: Refactor Login Page to use Clerk Authentication               │
│  🕒 Time Elapsed: 00:04:12    💰 Session Cost: $0.04 (Gemini Flash)          │
├──────────────────────────────────────────────────────────────────────────────┤
│  🐝 ACTIVE AGENTS (SWARM)                                                    │
│                                                                              │
│  ┌── [Agent-A: Frontend] ────────┐  ┌── [Agent-B: Backend] ──────────┐   │
│  │ Status: 🛠️ EXECUTING          │  │ Status: 🧠 PLANNING            │   │
│  │ Worktree: .worktrees/feat-ui  │  │ Worktree: .worktrees/feat-api  │   │
│  │ Action: npm install @clerk    │  │ Action: Reading auth_route.py  │   │
│  └───────────────────────────────┘  └────────────────────────────────┘   │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│  📜 LIVE LOGS (Multiplexed)                                                  │
│                                                                              │
│  [Agent-A] > Added @clerk/nextjs to package.json                             │
│  [Agent-B] > Found deprecated auth logic in /api/auth.ts                     │
│  [Orch]    > ⚠️ Agent-A encountered stderr: "Peer dep missing"               │
│  [Ralph]   > 🔄 Self-correcting Agent-A... (Attempt 1/5)                     │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│  ⌨️  USER CONTROL: [P]ause  [K]ill Swarm  [D]etach View  [A]ttach Agent-A    │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Interaction Design

- **Non-Blocking:** The TUI runs asynchronously. The user can type new commands into the input bar while agents continue working in the background.

- **Drill-Down:** Pressing the hotkey `A` (Attach) immediately suspends the TUI and switches the TMUX focus to the specific pane of Agent-A, allowing the human to take over the keyboard.

- **Panic Button:** Pressing `Ctrl+C` or `K` triggers an emergency stop, killing all child processes and giving the user the option to delete all ephemeral worktrees instantly.

## 3. The Physical Layout (TMUX)

Omni-Flow utilizes `libtmux` to manage the window geometry. This is the "Physical" layer where the actual work happens.

### 3.1 Session Hierarchy

- **Session Name:** `omni-flow`

- **Window 0 (**`control`**):** Runs the Python Orchestrator (The TUI described above).

- **Window 1 (**`agent-1`**):** Dedicated to Task A (e.g., Frontend).

- **Window 2 (**`agent-2`**):** Dedicated to Task B (e.g., Backend).

### 3.2 Agent Pane Configuration

Each Agent Window is further split into two panes to separate "Cognition" from "Execution":

```text
__________________________________________________
|                                                |
|  PANE 1: COGNITION (The Inner Monologue)       |
|  (Displays the raw LLM prompt/response cycle)  |
|                                                |
|  > Thinking: "I need to install the SDK..."    |
|________________________________________________|
|                                                |
|  PANE 2: EXECUTION (The Shell)                 |
|  (The actual bash terminal)                    |
|                                                |
|  $ npm install @clerk/nextjs                   |
|  $ npm audit fix                               |
|________________________________________________|
```

**UX Rationale:** This separation allows the human developer to see *why* an agent is doing something (Pane 1) alongside *what* it is doing (Pane 2).

## 4. The Strategic Interface (Web Dashboard)

For post-mortem analysis and cost tracking, Omni-Flow relies on the integrated observability stack.

### 4.1 The "Control Tower" (Helicone/Portkey)

- **URL:** `http://localhost:3000` (Self-hosted) or SaaS URL.

- **Key Metrics Displayed:**

- **Cost Per Feature:** "How much did the 'Dark Mode' feature cost to build?" (Aggregated trace tags).

- **Cache Hit Rate:** Visualizes savings from the Redis Semantic Cache.

- **Trace Timeline:** A waterfall view showing the latency of every LLM call, useful for debugging why an agent "hung" for 30 seconds.

## 5. Agent "Perception" UX

While not for the human, the "User Experience" for the Agent is critical. We optimize how the Agent "sees" the codebase to prevent hallucinations.

- **File Buffers:** Agents do not see the entire file. They use `read_file(start_line, end_line)` to view code in chunks, similar to a human scrolling.

- **DOM Snapshots:** For web tasks, the agent receives a "Pruned DOM" (interactive elements only) rather than the full HTML source, reducing token usage and noise.

- **Standardized Errors:** When a command fails, the UI wraps the `stderr` in a structured XML block `<error>...</error>` before feeding it back to the Ralph Loop, ensuring the agent recognizes it as a high-priority signal.

---
