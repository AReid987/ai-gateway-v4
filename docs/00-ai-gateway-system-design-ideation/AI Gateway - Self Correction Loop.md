---
type: Page
title: AI Gateway -> Self Correction Loop
description: null
icon: null
createdAt: '2026-01-05T15:16:45.524Z'
creationDate: 2026-01-05 09:16
modificationDate: 2026-01-05 09:17
tags: []
coverImage: null
---

# Self Correction Loop

Here is the **Level 2 Upgrade: The Self-Correction Loop**.

This turns your linear script into a resilient agent. If the agent makes a syntax error or a test fails, it doesn't give up. It reads the error message, adjusts its plan, and tries again—just like a human developer would.

### 🔄 The Updated Conductor: `omniflow.py` (v2)

Replace the `main` function in your previous script with this updated version.

```python
# ... imports (same as before) ...
def main():
    parser = argparse.ArgumentParser(description="Omni-Flow: The AI Orchestrator (Self-Correcting)")
    parser.add_argument("task", type=str, help="The task description")
    parser.add_argument("--repo", type=str, required=True, help="Path to local git repo")
    parser.add_argument("--model", type=str, default="anthropic/claude-3-5-sonnet")
    parser.add_argument("--base-branch", type=str, default="main")
    parser.add_argument("--keep", action="store_true", help="Keep env open")
    parser.add_argument("--retries", type=int, default=3, help="Max self-correction attempts")
    
    args = parser.parse_args()
    # --- SETUP (Same as before) ---
    console.print(Panel(f"[bold blue]Omni-Flow v2[/bold blue] initialized for: [green]{args.task}[/green]"))
    ai = UniversalModelClient(default_model=args.model)
    memory = EpisodicMemory()
    git = GitWorktreeManager(args.repo)
    tmux = TmuxOrchestrator()
    # Memory Retrieval
    mem_context = memory.recall(args.task)
    past_lessons = "\n".join(mem_context['past_solutions']) if mem_context['past_solutions'] else "None."
    golden_rules = "\n".join(mem_context['relevant_rules']) if mem_context['relevant_rules'] else "None."
    # Infrastructure
    try:
        worktree_path = git.create_worktree(args.task, base_branch=args.base_branch)
        env = tmux.create_agent_environment(args.task, worktree_path)
        action_pane = env["action_pane"]
    except Exception as e:
        console.print(f"[bold red]Infra Error:[/bold red] {e}")
        sys.exit(1)
    # --- THE RECURSIVE LOOP (The Upgrade) ---
    
    attempt = 0
    feedback = "" # Stores error messages from previous loops
    success = False
    while attempt < args.retries and not success:
        attempt += 1
        console.print(f"\n[bold yellow]--- Attempt {attempt}/{args.retries} ---[/bold yellow]")
        # 1. PLAN (Dynamic Prompting)
        system_prompt = f"""
        You are an elite DevOps Agent in a persistent TMUX terminal.
        
        CONTEXT:
        - Dir: {worktree_path}
        - Goal: {args.task}
        
        MEMORY (Long-Term):
        {golden_rules}
        
        FEEDBACK FROM PREVIOUS ATTEMPT (Short-Term):
        {feedback if feedback else "No previous errors. This is the first attempt."}
        
        INSTRUCTIONS:
        1. Return a valid SHELL SCRIPT to achieve the goal.
        2. IF there was feedback, FIX the previous error in your new plan.
        3. ALWAYS verify your work (e.g., if creating a file, cat it).
        4. Return ONLY the raw command string (no markdown).
        """
        console.print("[dim]🤖 Planning...[/dim]")
        command = ai.generate([{"role": "user", "content": system_prompt}], temperature=0.2)
        command = command.replace("```bash", "").replace("```", "").strip()
        console.print(Panel(command, title="Executing", border_style="cyan"))
        
        # 2. EXECUTE
        tmux.send_command(action_pane, command)
        
        with console.status("[bold green]Running & Observing...[/bold green]"):
            time.sleep(5) # Wait for command to finish
            output = tmux.read_output(action_pane, lines=50)
        # 3. JUDGE & LEARN
        judge_prompt = f"""
        Goal: {args.task}
        Command Executed: {command}
        Terminal Output:
        {output}
        
        1. Did this succeed? 
        2. If NO, what is the specific error?
        
        Return JSON: {{"success": true/false, "reason": "...", "error_summary": "..."}}
        """
        
        try:
            judgment_json = ai.generate([{"role": "user", "content": judge_prompt}], json_mode=True)
            import json
            judgment = json.loads(judgment_json)
        except:
            judgment = {"success": False, "reason": "JSON Parsing Failed", "error_summary": "AI output malformed"}
        if judgment["success"]:
            console.print(f"[bold green]✔ SUCCESS:[/bold green] {judgment['reason']}")
            memory.remember_execution(args.task, command, output, success=True)
            success = True
        else:
            console.print(f"[bold red]✖ FAILED:[/bold red] {judgment['reason']}")
            # Feed the failure back into the next loop
            feedback = f"Attempt {attempt} failed.\nCommand: {command}\nError: {judgment['error_summary']}\nOutput Snippet: {output[-200:]}"
            
            # Save the failure to memory too (crucial for ELF to learn what NOT to do)
            memory.remember_execution(args.task, command, output, success=False)
    # --- TEARDOWN ---
    if not success:
        console.print("[bold red]💀 Max retries reached. Agent failed.[/bold red]")
    if not args.keep:
        if Confirm.ask("Close environment?"):
            git.remove_worktree(args.task)
            tmux.close_environment(args.task)
```

### 🧠 Why this is a "Level 2" System

1. **Short-Term vs. Long-Term Memory:**

- **Long-Term (**`golden_rules`**):** "Never delete the database in production." (Persists forever).

- **Short-Term (**`feedback` **variable):** "I just tried `apt-get` but I don't have sudo." (Persists only for this session).

- This distinction prevents the agent from looping the same error endlessly.

1. **Visual Debugging:**

- By printing the `Panel(command)`, you (the human supervisor) can see exactly what the agent is trying to fix.

- If it gets stuck, you can actually **jump into the tmux session yourself**, fix the error manually, and then let the agent continue (because the agent reads the *current* terminal state, not just its own history).

### ⚡ Next Step: Multi-Agent Swarm?

You now have a **Solitary Super-Agent**.
The "God Mode" of `agor` and `claude-flow` involves multiple agents working at once.

**Would you like me to sketch out the** `SwarmManager` **class?**

- It would allow you to run: `python swarm.py "Refactor the backend" --agents 3`.

- It spawns 3 separate tmux windows.

- It assigns Agent A to "Database", Agent B to "API", and Agent C to "Tests" simultaneously.

