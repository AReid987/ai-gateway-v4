---
type: Page
title: TUI Architecture
description: Design and communication protocol for the Textual UI Console
createdAt: '2026-01-28T12:00:00.000Z'
tags: [tui, architecture, gateway]
---

# TUI Architecture

The **TUI Console** (`apps/tui-console`) serves as the "Mission Control" interface for the AI Gateway. It provides a real-time, terminal-based dashboard for interacting with the agent swarm.

## 1. High-Level Design

- **Framework**: Built with `Textual` (Python).
- **Communication**: Interacts with `apps/gateway` via HTTP REST API.
- **State**: Stateless client; displays real-time events pushed/polled from the Gateway.

## 2. Component Structure

- **Sidebar (`#sidebar`)**: Displays active agent pools (e.g., Hive Architect, Exo Cluster).
- **Chat Log (`#chat-log`)**: A scrolling log of user commands and system responses.
- **Input Area**: Where the user types high-level objectives (e.g., "Refactor the login page").

## 3. Communication Protocol

### Sending Tasks

When a user submits a task, the TUI sends a POST request to the Gateway:

**Endpoint:** `POST /v1/orchestrate`

**Payload:**
```json
{
  "task": "Build a React component for the user profile"
}
```

**Response (Synchronous for now):**
Returns the decomposition plan and initial results.

### Event Streaming (Planned)

Future versions will use Server-Sent Events (SSE) or WebSockets to stream:
- Real-time agent status ("Planning...", "Executing...").
- Terminal output from `TmuxOrchestrator`.

## 4. Source Code Mapping

- **TUI Entry Point**: `apps/tui-console/src/app.py`
- **Gateway Endpoint**: `apps/gateway/src/main.py` (`@app.post("/v1/orchestrate")`)
