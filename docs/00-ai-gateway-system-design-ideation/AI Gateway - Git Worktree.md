---
type: Page
title: AI Gateway -> Git Worktree
description: null
icon: null
createdAt: '2026-01-05T15:00:28.978Z'
creationDate: 2026-01-05 09:00
modificationDate: 2026-01-05 09:01
tags: []
coverImage: null
---

# AI Gateway -> Git Worktree Manager

Here is the `GitWorktreeManager` class for Track 1.

This component is the "physics engine" of your architecture. It allows multiple agents to work on the same codebase simultaneously without colliding. Instead of fighting over the `main` branch or a single directory, this manager spins up ephemeral, isolated copies of the repo (worktrees) for every task.

### 🌳 The Manager: `GitWorktreeManager`

Save this as `worktree_manager.py`.

```python
import os
import subprocess
import shutil
from pathlib import Path
from typing import List, Optional, Dict
class GitWorktreeManager:
    """
    Track 1: The Fractal Workspace.
    Manages isolated git worktrees to allow parallel agent execution.
    Each agent gets its own directory and branch, linked to the main repo.
    """
    def __init__(self, repo_path: str):
        """
        Args:
            repo_path (str): Absolute path to the main git repository.
        """
        self.repo_path = Path(repo_path).resolve()
        if not (self.repo_path / ".git").exists():
            raise ValueError(f"❌ Path is not a valid git repository: {self.repo_path}")
        
        # We store all agent worktrees in a hidden folder to keep things clean
        self.worktrees_dir = self.repo_path / ".worktrees"
        self.worktrees_dir.mkdir(exist_ok=True)
        
        # Ensure .worktrees is ignored so we don't commit agent environments
        self._ensure_gitignore()
    def create_worktree(self, task_name: str, base_branch: str = "main") -> str:
        """
        Creates a new isolated environment (branch + directory) for an agent.
        
        Args:
            task_name (str): ID for the task (e.g., 'auth-refactor', 'ticket-123').
            base_branch (str): The branch to branch off from.
            
        Returns:
            str: The absolute path to the new isolated workspace.
        """
        # Sanitize task name for branch/folder usage
        safe_name = "".join([c if c.isalnum() else "-" for c in task_name]).lower()
        branch_name = f"agent/{safe_name}"
        worktree_path = self.worktrees_dir / safe_name
        if worktree_path.exists():
            print(f"⚠️  Worktree '{safe_name}' already exists. Reusing it.")
            return str(worktree_path)
        print(f"🔨 Creating workspace for task: {task_name}...")
        
        try:
            # Create the worktree and the new branch simultaneously
            # git worktree add -b <new_branch> <path> <base_branch>
            self._run_git([
                "worktree", "add", 
                "-b", branch_name, 
                str(worktree_path), 
                base_branch
            ])
            return str(worktree_path)
            
        except subprocess.CalledProcessError as e:
            # Handle case where branch might already exist but worktree doesn't
            if "already exists" in str(e):
                print(f"🔄 Branch {branch_name} exists, checking out directly...")
                self._run_git(["worktree", "add", str(worktree_path), branch_name])
                return str(worktree_path)
            raise e
    def remove_worktree(self, task_name: str, delete_branch: bool = False):
        """
        Cleans up the workspace after the agent finishes or fails.
        """
        safe_name = "".join([c if c.isalnum() else "-" for c in task_name]).lower()
        worktree_path = self.worktrees_dir / safe_name
        branch_name = f"agent/{safe_name}"
        if not worktree_path.exists():
            print(f"⚠️  Worktree {safe_name} not found.")
            return
        print(f"🧹 Pruning workspace: {safe_name}")
        
        # 1. Remove the worktree registration
        self._run_git(["worktree", "remove", str(worktree_path), "--force"])
        
        # 2. (Optional) Delete the branch if it was a throwaway experiment
        if delete_branch:
             print(f"🗑️  Deleting branch: {branch_name}")
             self._run_git(["branch", "-D", branch_name])
    def list_worktrees(self) -> List[str]:
        """Returns a list of active agent workspace paths."""
        output = self._run_git(["worktree", "list", "--porcelain"])
        # Parse porcelain output to get paths
        paths = [line.split()[1] for line in output.splitlines() if line.startswith("worktree ")]
        return paths
    def _run_git(self, args: List[str]) -> str:
        """Helper to run git commands in the context of the main repo."""
        result = subprocess.run(
            ["git"] + args,
            cwd=str(self.repo_path),
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    def _ensure_gitignore(self):
        """Ensures the .worktrees directory is ignored."""
        gitignore_path = self.repo_path / ".gitignore"
        if not gitignore_path.exists():
            with open(gitignore_path, "w") as f:
                f.write(".worktrees/\n")
            return
        with open(gitignore_path, "r") as f:
            if ".worktrees/" in f.read():
                return
        with open(gitignore_path, "a") as f:
            f.write("\n.worktrees/\n")
```

### 🔬 How it Works in the "Omni-Flow"

1. **Isolation:** When you ask the agent to "Update the CSS," the manager creates a folder `.worktrees/update-css` and a git branch `agent/update-css`.

2. **Context:** The agent (running in `tmux` or `docker`) is `cd`'d into this specific folder.

3. **Safety:** If the agent deletes `src/main.py` by accident, it only happens in its isolated folder. The main repo remains untouched.

4. **Parallelism:** You can have Agent A working in `.worktrees/database-fix` and Agent B in `.worktrees/frontend-reskin` at the exact same time.

### ⚡ Usage Example

This shows how you would combine the `UniversalModelClient` (Track 4) with this `GitWorktreeManager` (Track 1) to start a task.

```python
from worktree_manager import GitWorktreeManager
from model_client import UniversalModelClient
# 1. Setup the specific repo you want to work on
repo_path = "/home/user/projects/my-app"
wm = GitWorktreeManager(repo_path)
ai = UniversalModelClient()
# 2. Define a task
task = "refactor-login-component"
# 3. Create the isolated environment (Track 1)
# This returns something like: /home/user/projects/my-app/.worktrees/refactor-login
workspace_path = wm.create_worktree(task) 
# 4. Agent gets to work (Track 4)
print(f"🤖 Agent starting work in: {workspace_path}")
# In a real scenario, you would pass 'workspace_path' to the Tmux orchestrator
# asking it to open a terminal THERE.
instructions = f"You are working in {workspace_path}. List the files here and plan the refactor."
response = ai.generate([{"role": "user", "content": instructions}])
print(response)
# 5. Cleanup when done
# wm.remove_worktree(task)
```

