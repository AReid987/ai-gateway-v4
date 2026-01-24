---
type: Page
title: AI Gateway -> TMUX Orchestrator
description: null
icon: null
createdAt: '2026-01-05T15:14:12.840Z'
creationDate: 2026-01-05 09:14
modificationDate: 2026-01-05 09:14
tags: []
coverImage: null
---

# TMUX Orchestrator

Here is the `TmuxOrchestrator` class.

This component is the "physical body" of the agent. While the `GitWorktreeManager` prepares the *room* (the directory), this orchestrator opens the *door*, walks in, and starts typing commands. It uses `libtmux` to manage persistent terminal sessions that you can attach to and watch in real-time.

### 🖥️ The Interface: `TmuxOrchestrator`

Save this as `tmux_orchestrator.py`.

```python
import libtmux
import os
import time
from typing import Optional, List, Dict
class TmuxOrchestrator:
    """
    Track 1 & 3: The Execution Layer.
    Manages tmux sessions, windows, and panes.
    Allows agents to run commands in persistent, isolated terminals.
    """
    def __init__(self, session_name: str = "omni-flow"):
        """
        Connects to the local tmux server and retrieves/creates the main session.
        """
        self.server = libtmux.Server()
        self.session_name = session_name
        
        # Find existing session or create a new one
        try:
            self.session = self.server.find_where({"session_name": session_name})
        except Exception:
            self.session = None
        if not self.session:
            print(f"🖥️  Creating new tmux session: {session_name}")
            self.session = self.server.new_session(session_name=session_name)
        else:
            print(f"🔗 Connected to existing tmux session: {session_name}")
    def create_agent_environment(self, task_name: str, worktree_path: str) -> Dict[str, any]:
        """
        Creates a dedicated tmux window for an agent, splits it, and sets the CWD.
        
        Layout:
        -------------------
        |     ACTION      |  (Pane 0: Where the agent types commands)
        |                 |
        -------------------
        |     MONITOR     |  (Pane 1: For background processes/servers)
        -------------------
        """
        # Sanitize window name
        window_name = f"task-{task_name}"
        
        # Check if window already exists
        if self.session.find_where({"window_name": window_name}):
            print(f"⚠️  Window {window_name} already exists.")
            return self.get_agent_panes(task_name)
        # Create new window
        print(f"🪟 Spawning terminal for: {task_name}")
        window = self.session.new_window(attach=False, window_name=window_name)
        
        # Rename the default pane and set directory
        main_pane = window.attached_pane
        self._set_pane_cwd(main_pane, worktree_path)
        
        # Split window vertically to create a "Monitor" pane
        monitor_pane = window.split_window(vertical=True)
        self._set_pane_cwd(monitor_pane, worktree_path)
        return {
            "window": window,
            "action_pane": main_pane,
            "monitor_pane": monitor_pane
        }
    def send_command(self, pane, command: str, execute: bool = True):
        """
        Types a command into the specific pane.
        """
        # enter=True sends the return key (executes the command)
        pane.send_keys(command, enter=execute)
    def read_output(self, pane, lines: int = 50) -> str:
        """
        Reads the last N lines from the terminal history (Buffer).
        Critical for the agent to see if its command failed.
        """
        # capture_pane returns a list of strings
        output = pane.capture_pane(start=-lines)
        if isinstance(output, list):
            return "\n".join(output)
        return output
    def close_environment(self, task_name: str):
        """
        Kills the window associated with the task.
        """
        window_name = f"task-{task_name}"
        window = self.session.find_where({"window_name": window_name})
        if window:
            print(f"🛑 Closing terminal for: {task_name}")
            window.kill_window()
    def get_agent_panes(self, task_name: str) -> Optional[Dict[str, any]]:
        """Helper to retrieve panes if the window already exists."""
        window_name = f"task-{task_name}"
        window = self.session.find_where({"window_name": window_name})
        if not window:
            return None
        
        panes = window.panes
        return {
            "window": window,
            "action_pane": panes[0],
            "monitor_pane": panes[1] if len(panes) > 1 else None
        }
    def _set_pane_cwd(self, pane, path: str):
        """Forces the pane to change directory to the worktree."""
        # 1. Send 'cd' command
        pane.send_keys(f"cd {path}", enter=True)
        # 2. Clear screen for cleanliness
        pane.send_keys("clear", enter=True)
```

### 🎼 The "Omni-Flow" Integration (Tracks 1 + 3 + 4)

Here is how you combine the **Manager**, the **Socket**, and the **Orchestrator** to create a living, breathing agent that writes code in a real terminal.

```python
# main.py
import time
from model_client import UniversalModelClient
from worktree_manager import GitWorktreeManager
from tmux_orchestrator import TmuxOrchestrator
# 1. CONFIGURATION
REPO_PATH = "/path/to/your/local/repo" # <--- Change this
TASK_NAME = "fix-header-bug"
# 2. INITIALIZE SYSTEMS
ai = UniversalModelClient(default_model="anthropic/claude-3-5-sonnet") # Or "ollama/llama3"
git_manager = GitWorktreeManager(REPO_PATH)
tmux_orch = TmuxOrchestrator()
# 3. PREPARE ENVIRONMENT (The "Agor" / "cmux" style isolation)
print("--- 1. Setting up Worktree ---")
worktree_path = git_manager.create_worktree(TASK_NAME)
print("--- 2. Spawning Terminals ---")
env = tmux_orch.create_agent_environment(TASK_NAME, worktree_path)
action_pane = env["action_pane"]
# 4. AGENT EXECUTION LOOP (The "Auto-Claude" Logic)
# Simple loop: Plan -> Execute -> Check Output
instruction = f"We are in {worktree_path}. List the files, then create a file named 'fix.txt' with the content 'Fixed'."
# Step A: Ask AI what to do
print("--- 3. AI Planning ---")
prompt = f"You are a CLI agent. Your goal is: {instruction}. Return ONLY the shell command to run. No markdown."
command = ai.generate([{"role": "user", "content": prompt}])
print(f"🤖 Agent wants to run: {command}")
# Step B: Execute in Tmux
tmux_orch.send_command(action_pane, command)
# Wait for execution...
time.sleep(2)
# Step C: Read the result (The Eyes of the agent)
output = tmux_orch.read_output(action_pane, lines=10)
print(f"--- 4. Terminal Output ---\n{output}")
# 5. VALIDATION & CLEANUP
if "Fixed" in output or "fix.txt" in output:
    print("✅ Success detected.")
    # git_manager.remove_worktree(TASK_NAME) # Optional cleanup
    # tmux_orch.close_environment(TASK_NAME)
else:
    print("⚠️  Verification needed.")
```

### 📋 Prerequisites

To run this specifically, you need:

1. `pip install libtmux`

2. **Tmux installed** on your OS (`sudo apt install tmux` or `brew install tmux`).

3. A generic git repo to test on.

**This completes the "Body" (Files + Terminal) and the "Brain" (Model Adapter).**

The final missing piece is the **"Soul" (Memory & Learning)** from Track 2 (`ELF` / `ruvector`). Without this, the agent is smart but has amnesia.

