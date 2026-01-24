---
type: Page
title: AI Gateway -> Episodic Memory
description: null
icon: null
createdAt: '2026-01-05T15:14:52.863Z'
creationDate: 2026-01-05 09:14
modificationDate: 2026-01-05 09:15
tags: []
coverImage: null
---

# Episodic Memory

Here is the `EpisodicMemory` class for Track 2.

This component gives your agent "Long-Term Memory." Without it, every time you ask the agent to "fix a React bug," it has to figure it out from scratch. With this, if it solved a similar bug last week, it pulls that solution (and the lessons learned) instantly.

We will use **ChromaDB** (a standard, open-source, local-first vector database) to power the semantic search.

### 🧠 The Soul: `EpisodicMemory`

Save this as `memory.py`.

```python
import chromadb
from chromadb.utils import embedding_functions
import json
from typing import List, Dict, Optional
from datetime import datetime
class EpisodicMemory:
    """
    Track 2: The Golden Rule.
    Implements a RAG (Retrieval-Augmented Generation) system for agent experiences.
    Stores 'Golden Rules' and past task executions to prevent repeating mistakes.
    """
    def __init__(self, persistence_path: str = "./memory_db"):
        """
        Initialize the local vector database.
        """
        # Setup ChromaDB (persistent local storage)
        self.client = chromadb.PersistentClient(path=persistence_path)
        
        # Use default Sentence Transformer for embeddings (runs locally, no API cost)
        self.ef = embedding_functions.DefaultEmbeddingFunction()
        
        # Collection 1: Task History (What did I do?)
        self.history_collection = self.client.get_or_create_collection(
            name="agent_history",
            embedding_function=self.ef
        )
        
        # Collection 2: Golden Rules (What did I learn?)
        # This mirrors the 'ELF' concept of high-level principles
        self.rules_collection = self.client.get_or_create_collection(
            name="golden_rules",
            embedding_function=self.ef
        )
        
        print(f"🧠 Memory initialized at: {persistence_path}")
    def remember_execution(self, task: str, code: str, result: str, success: bool):
        """
        Stores a specific task execution.
        """
        timestamp = datetime.now().isoformat()
        
        # Metadata allows us to filter later (e.g., only show me SUCCESSFUL examples)
        metadata = {
            "timestamp": timestamp,
            "success": success,
            "type": "execution"
        }
        
        # We store the task as the document, but embed the combined context
        document = json.dumps({
            "task": task,
            "code_snippet": code,
            "result_summary": result
        })
        
        self.history_collection.add(
            documents=[document],
            metadatas=[metadata],
            ids=[f"exec_{timestamp}"]
        )
        print("💾 Experience saved.")
    def add_golden_rule(self, category: str, rule: str):
        """
        Manually or automatically adds a high-level principle.
        Example: "When using Docker on Mac, always check exposed ports."
        """
        self.rules_collection.add(
            documents=[rule],
            metadatas=[{"category": category, "type": "rule"}],
            ids=[f"rule_{datetime.now().timestamp()}"]
        )
        print(f"📜 Golden Rule added: {category}")
    def recall(self, current_task: str, n_results: int = 3) -> Dict[str, List[str]]:
        """
        Retrieves relevant past experiences and rules for the current task.
        """
        print(f"🔍 Searching memory for: '{current_task}'...")
        
        # 1. Find similar past tasks
        history = self.history_collection.query(
            query_texts=[current_task],
            n_results=n_results,
            # content=True filters for successes if you want
            where={"success": True} 
        )
        
        # 2. Find relevant Golden Rules
        rules = self.rules_collection.query(
            query_texts=[current_task],
            n_results=n_results
        )
        
        return {
            "past_solutions": history['documents'][0],
            "relevant_rules": rules['documents'][0]
        }
```

### 🧬 Integration: The "Self-Improving" Loop

Here is how you update your main loop to include the memory. This creates the **ELF** (Emergent Learning Framework) loop: `Retrieve -> Plan -> Execute -> Reflect -> Store`.

1. **Prerequisites:**
`pip install chromadb`

2. **Updated Workflow Code:**

```python
# main_with_memory.py (Snippet)
from memory import EpisodicMemory
# ... existing imports (UniversalModelClient, etc.) ...
memory = EpisodicMemory()
ai = UniversalModelClient()
current_task = "Write a Dockerfile for a FastAPI app"
# --- STEP 1: RETRIEVAL (The "Context Injection") ---
# Before doing anything, the agent asks: "Have I done this before?"
context = memory.recall(current_task)
history_str = "\n".join(context["past_solutions"])
rules_str = "\n".join(context["relevant_rules"])
print(f"💡 Found {len(context['past_solutions'])} relevant past solutions.")
# --- STEP 2: AUGMENTED PROMPT ---
system_prompt = f"""
You are an expert developer.
Here are 'Golden Rules' you must follow based on past lessons:
{rules_str}
Here are examples of code that worked for similar tasks in the past:
{history_str}
"""
user_prompt = f"Task: {current_task}. Provide the solution."
# --- STEP 3: EXECUTION (Standard Track 4) ---
response = ai.generate([
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
])
print("🤖 Solution:\n", response)
# --- STEP 4: REFLECTION (The "ELF" Component) ---
# After execution, we ask the model to judge itself or user provides feedback.
# (In a real loop, you'd run the code, check for errors, and use that as 'success')
was_successful = True # Mock result
memory.remember_execution(
    task=current_task, 
    code=response, 
    result="Build successful", 
    success=was_successful
)
if was_successful:
    # Optional: Ask AI to extract a general rule from this success
    rule_extraction_prompt = f"Extract a one-sentence 'Golden Rule' from this successful Dockerfile creation: {response}"
    new_rule = ai.generate([{"role": "user", "content": rule_extraction_prompt}])
    memory.add_golden_rule("docker", new_rule)
```

### 🧩 The Complete Picture

You now have the **"Greatest Hits" Architecture**:

1. `UniversalModelClient` **(Track 4):** Breaks the vendor lock-in.

2. `GitWorktreeManager` **(Track 1):** Provides the physical isolation for parallel work.

3. `TmuxOrchestrator` **(Track 3):** Provides the persistent terminal interface.

4. `EpisodicMemory` **(Track 2):** Provides the brain that gets smarter over time.

This codebase is modular. You can swap out Chroma for Postgres (pgvector) or Tmux for Docker API calls later if needed, but this setup is the fastest way to get a functional, "optimal" agent running locally.

