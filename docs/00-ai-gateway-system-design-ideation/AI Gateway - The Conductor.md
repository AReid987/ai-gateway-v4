---
type: Page
title: AI Gateway -> The Conductor
description: null
icon: null
createdAt: '2026-01-05T15:15:55.504Z'
creationDate: 2026-01-05 09:15
modificationDate: 2026-01-05 09:16
tags: []
coverImage: null
---

# The Conductor

Here is the **Conductor Script**: `omniflow.py`.

This is the executable that binds the Brain, Body, and Soul together. It creates a seamless CLI experience where you input a task, and the system spins up the isolated infrastructure, consults its memory, and executes the work.

### 🎼 The Conductor: `omniflow.py`

```python
import sys
import time
import argparse
import os
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
# Import our custom tracks
from model_client import UniversalModelClient
from worktree_manager import GitWorktreeManager
from tmux_orchestrator import TmuxOrchestrator
from memory import EpisodicMemory
# Initialize Rich Console for pro-level CLI output
console = Console()
def main():
    parser = argparse.ArgumentParser(description="Omni-Flow: The AI Orchestrator")
    parser.add_argument("task", type=str, help="The task description (e.g., 'Refactor auth logic')")
    parser.add_argument("--repo", type=str, required=True, help="Path to the local git repository")
    parser.add_argument("--model", type=str, default="anthropic/claude-3-5-sonnet", help="Model to use (default: claude-3-5-sonnet)")
    parser.add_argument("--base-branch", type=str, default="main", help="Branch to fork from")
    parser.add_argument("--keep", action="store_true", help="Keep the environment open after completion")
    
    args = parser.parse_args()
    # --- PHASE 1: INITIALIZATION ---
    console.print(Panel(f"[bold blue]Omni-Flow[/bold blue] initialized for: [green]{args.task}[/green]"))
    
    try:
        # Initialize components
        # Note: Ensure you have your API keys set in your environment (ANTHROPIC_API_KEY, etc.)
        ai = UniversalModelClient(default_model=args.model)
        memory = EpisodicMemory() # Loads from ./memory_db
        git = GitWorktreeManager(args.repo)
        tmux = TmuxOrchestrator()
    except Exception as e:
        console.print(f"[bold red]Startup Error:[/bold red] {e}")
        sys.exit(1)
    # --- PHASE 2: MEMORY RETRIEVAL (Track 2) ---
    console.print("[dim]🧠 Consultng memory...[/dim]")
    mem_context = memory.recall(args.task)
    
    past_lessons = "\n".join(mem_context['past_solutions']) if mem_context['past_solutions'] else "No exact matches."
    golden_rules = "\n".join(mem_context['relevant_rules']) if mem_context['relevant_rules'] else "No specific rules found."
    
    if len(mem_context['relevant_rules']) > 0:
        console.print(f"[yellow]⚠️  Golden Rules Found:[/yellow]\n{golden_rules}")
    # --- PHASE 3: INFRASTRUCTURE SETUP (Track 1 & 3) ---
    console.print("[dim]🏗️  Building isolated universe...[/dim]")
    try:
        worktree_path = git.create_worktree(args.task, base_branch=args.base_branch)
        env = tmux.create_agent_environment(args.task, worktree_path)
        action_pane = env["action_pane"]
        console.print(f"[bold green]✔ Environment Ready:[/bold green] {worktree_path}")
    except Exception as e:
        console.print(f"[bold red]Infra Error:[/bold red] {e}")
        sys.exit(1)
    # --- PHASE 4: AGENT EXECUTION LOOP (Track 4) ---
    # In a full system, this would be a loop. For this specific 'Best Hits' demo, 
    # we implement a "One-Shot Planner" that generates a shell script.
    
    system_prompt = f"""
    You are an elite DevOps & Software Agent.
    You are currently in a persistent TMUX terminal.
    
    CONTEXT:
    - Working Directory: {worktree_path}
    - Repository: {args.repo}
    - Goal: {args.task}
    
    MEMORY & GUIDELINES:
    {golden_rules}
    
    PAST LESSONS:
    {past_lessons}
    
    INSTRUCTIONS:
    1. Analyze the goal.
    2. Return a valid SHELL SCRIPT (bash) to achieve the goal.
    3. Include verification steps (e.g., 'grep' or 'python -m pytest').
    4. Do not use markdown blocks (```bash). Just return the raw command string.
    5. If the task is complex, chain commands with '&&'.
    """
    console.print("[dim]🤖 AI Planning execution...[/dim]")
    plan_command = ai.generate([{"role": "user", "content": system_prompt}], temperature=0.2)
    
    # Cleaning any potential markdown wrapper just in case
    plan_command = plan_command.replace("```bash", "").replace("```", "").strip()
    console.print(Panel(f"[bold]Executing Command:[/bold]\n{plan_command}", title="Agent Action", border_style="cyan"))
    
    # Send to TMUX
    tmux.send_command(action_pane, plan_command)
    
    # --- PHASE 5: OBSERVATION & MEMORY ENCODING ---
    with console.status("[bold green]Watching execution...[/bold green]", spinner="dots"):
        time.sleep(5) # Give it time to run (in production, use a loop to poll for prompt return)
        output = tmux.read_output(action_pane, lines=50)
    console.print("[dim]📝 Analyzing output...[/dim]")
    
    # Self-Correction / Success Check
    # We ask the AI to verify if the output looks successful
    judge_prompt = f"""
    Goal: {args.task}
    Command Executed: {plan_command}
    Terminal Output:
    {output}
    
    Did this succeed? Return JSON: {{"success": true/false, "reason": "why"}}
    """
    
    judgment_json = ai.generate([{"role": "user", "content": judge_prompt}], json_mode=True)
    import json
    judgment = json.loads(judgment_json)
    if judgment["success"]:
        console.print(f"[bold green]✔ SUCCESS:[/bold green] {judgment['reason']}")
        memory.remember_execution(args.task, plan_command, output, success=True)
    else:
        console.print(f"[bold red]✖ FAILED:[/bold red] {judgment['reason']}")
        memory.remember_execution(args.task, plan_command, output, success=False)
        # Here you would trigger a "retry" loop in v2
    # --- PHASE 6: CLEANUP ---
    if not args.keep:
        if Confirm.ask("Close environment and remove worktree?"):
            git.remove_worktree(args.task)
            tmux.close_environment(args.task)
            console.print("[bold]🧹 Cleanup complete.[/bold]")
    else:
        console.print(f"[yellow]Environment left open at:[/yellow] {worktree_path}")
        console.print(f"Attach manually: [bold]tmux a -t omni-flow[/bold]")
if __name__ == "__main__":
    main()
```

### 🚀 How to Launch It

1. **Install dependencies:**

```bash
pip install rich libtmux litellm chromadb
```

1. **Environment Variables:**
Ensure you have at least one key set (e.g., `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`). If you are using Ollama locally, no key is needed, but you must pass `--model ollama/llama3`.

2. **Run the Conductor:**

```bash
# Example: Ask it to create a new file in your current repo
python omniflow.py "Create a README.md with a Hello World message" --repo $(pwd)
```

1. **Watch the Magic:**

- It will create a folder `.worktrees/create-a-readme...`

- It will open a background tmux window.

- It will execute the file creation.

- It will verify success.

- It will ask you if you want to clean up.

### 🔮 The Next Step (Interactive Evolution)

You now have a fully functional "Level 1" Orchestrator. The "Level 2" upgrade (from projects like `claude-flow` or `ELF`) is **Recursive Error Handling**.

