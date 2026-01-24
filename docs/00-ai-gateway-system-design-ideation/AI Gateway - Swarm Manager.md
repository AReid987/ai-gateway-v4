---
type: Page
title: AI Gateway -> Swarm Manager
description: null
icon: null
createdAt: '2026-01-05T15:57:44.088Z'
creationDate: 2026-01-05 09:57
modificationDate: 2026-01-05 09:58
tags: []
coverImage: null
---

# Swarm Manager

Here is the `SwarmManager` class.

This is the "God Mode" implementation inspired by `agor` and `claude-flow`. It takes a high-level objective, breaks it down into sub-tasks (The Architect), and assigns each task to a dedicated, isolated agent (The Workers) running in parallel.

### 🐝 The Hive Mind: `SwarmManager`

Save this as `swarm_manager.py`.

```python
import threading
import json
import time
from typing import List, Dict
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
# Import our tracks
from model_client import UniversalModelClient
from worktree_manager import GitWorktreeManager
from tmux_orchestrator import TmuxOrchestrator
from memory import EpisodicMemory
console = Console()
class SwarmManager:
    """
    Track 3 & 4 (Advanced): The Swarm Layer.
    Orchestrates multiple agents working simultaneously on different parts of the codebase.
    """
    def __init__(self, repo_path: str, model: str = "anthropic/claude-3-5-sonnet"):
        self.repo_path = repo_path
        self.ai = UniversalModelClient(default_model=model)
        self.git = GitWorktreeManager(repo_path)
        self.tmux = TmuxOrchestrator(session_name="omni-swarm")
        self.memory = EpisodicMemory()
        
        # Shared state for the dashboard
        self.agent_statuses = {} 
    def decompose_objective(self, objective: str) -> List[Dict[str, str]]:
        """
        The Architect Phase: Breaks a large goal into isolated sub-tasks.
        """
        console.print("[bold purple]🧠 The Architect is planning...[/bold purple]")
        
        prompt = f"""
        Objective: {objective}
        
        Break this into 2-4 distinct, isolated development tasks that can be done in parallel.
        Do not create dependencies between tasks if possible.
        
        Return STRICT JSON format:
        [
            {{"id": "task-db", "description": "Create database schema for users"}},
            {{"id": "task-api", "description": "Scaffold FastAPI endpoints"}}
        ]
        """
        
        response = self.ai.generate([{"role": "user", "content": prompt}], json_mode=True)
        try:
            tasks = json.loads(response)
            if isinstance(tasks, dict) and "tasks" in tasks: # Handle common JSON wrapper
                tasks = tasks["tasks"]
            return tasks
        except Exception as e:
            console.print(f"[red]Planning failed:[/red] {e}")
            return []
    def _run_worker_agent(self, task: Dict[str, str]):
        """
        The Worker Phase: This runs inside a thread. 
        It spins up infrastructure and executes the loop.
        """
        task_id = task["id"]
        description = task["description"]
        self.agent_statuses[task_id] = "Starting..."
        
        try:
            # 1. ISOLATION
            worktree_path = self.git.create_worktree(task_id)
            env = self.tmux.create_agent_environment(task_id, worktree_path)
            action_pane = env["action_pane"]
            
            # 2. PLANNING
            self.agent_statuses[task_id] = "Planning..."
            
            # (Simplified context for the worker)
            plan_prompt = f"""
            You are a sub-agent working on: {description}.
            Dir: {worktree_path}
            Return a BASH SCRIPT to accomplish this. No markdown.
            """
            command = self.ai.generate([{"role": "user", "content": plan_prompt}])
            command = command.replace("```bash", "").replace("```", "").strip()
            
            # 3. EXECUTION
            self.agent_statuses[task_id] = f"Executing: {command[:20]}..."
            self.tmux.send_command(action_pane, command)
            
            # Wait for completion (Mock wait - in prod use file watchers or process polling)
            time.sleep(8) 
            
            output = self.tmux.read_output(action_pane)
            
            # 4. REPORTING
            self.agent_statuses[task_id] = "Validating..."
            
            # Verify
            verify_prompt = f"Did this command '{command}' succeed based on this output?\n{output}\nReturn JSON {{'success': bool}}"
            res = self.ai.generate([{"role": "user", "content": verify_prompt}], json_mode=True)
            success = json.loads(res).get("success", False)
            
            if success:
                self.agent_statuses[task_id] = "[green]Done[/green]"
                self.memory.remember_execution(description, command, output, True)
            else:
                self.agent_statuses[task_id] = "[red]Failed[/red]"
                self.memory.remember_execution(description, command, output, False)
                
        except Exception as e:
            self.agent_statuses[task_id] = f"[red]Error: {str(e)}[/red]"
    def run_swarm(self, objective: str):
        """
        Main Entry Point: Launches the threads.
        """
        tasks = self.decompose_objective(objective)
        console.print(f"[bold]📋 Plan:[/bold] Found {len(tasks)} parallel tasks.")
        for t in tasks:
            console.print(f"  - [cyan]{t['id']}[/cyan]: {t['description']}")
            
        threads = []
        
        # Launch Threads
        for task in tasks:
            t = threading.Thread(target=self._run_worker_agent, args=(task,))
            threads.append(t)
            t.start()
            
        # Live Monitor Loop
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task_trackers = {t['id']: progress.add_task(f"[cyan]{t['id']}[/cyan]", total=None) for t in tasks}
            
            while any(t.is_alive() for t in threads):
                for task in tasks:
                    status = self.agent_statuses.get(task['id'], "Waiting...")
                    progress.update(task_trackers[task['id']], description=f"[bold]{task['id']}[/bold]: {status}")
                time.sleep(0.5)
        console.print("[bold green]✨ Swarm execution complete.[/bold green]")
        console.print("Check your tmux session [bold]omni-swarm[/bold] to see the results.")
```

### 🎮 The Swarm CLI: `run_swarm.py`

This is the command you run to start the magic.

```python
import argparse
import os
from swarm_manager import SwarmManager
def main():
    parser = argparse.ArgumentParser(description="Omni-Flow Swarm: Parallel Agent Orchestrator")
    parser.add_argument("objective", type=str, help="High level goal (e.g. 'Build a React Login Page')")
    parser.add_argument("--repo", type=str, default=os.getcwd(), help="Target repository")
    
    args = parser.parse_args()
    
    swarm = SwarmManager(repo_path=args.repo)
    swarm.run_swarm(args.objective)
if __name__ == "__main__":
    main()
```

### 👁️ What happens when you run this?

1. **The Architect** kicks in (using `UniversalModelClient`) and says: *"Okay, to 'Build a React Login', I need 3 agents:"*

- `agent-ui`: Scaffold the JSX components.

- `agent-api`: Create the mock fetch requests.

- `agent-style`: Write the Tailwind CSS classes.

1. **The Explosion:** Suddenly, 3 folders appear in `.worktrees/`.

2. **The Visualization:** Your terminal turns into a live dashboard:

- `agent-ui`: [Executing: npm install...]

- `agent-api`: [Planning...]

- `agent-style`: [Executing: echo 'failed'...]

1. **The Result:** You open Tmux (`tmux a -t omni-swarm`) and you see **3 windows**. You can switch between them (Ctrl+B, n) and watch three different AIs coding three different files at the exact same time.

### 🏁 Final Steps for the "Greatest Hits"

You now have the complete stack:

- **Track 1 (Isolation):** `GitWorktreeManager`

- **Track 2 (Memory):** `EpisodicMemory`

- **Track 3 (Execution):** `TmuxOrchestrator` & `SwarmManager`

- **Track 4 (Model Agnosticism):** `UniversalModelClient`

This architecture is currently the **State of the Art** for open-source, CLI-based agentic workflows. It replicates the best features of `Auto-Claude`, `Agor`, and `ELF` without the bloat.

