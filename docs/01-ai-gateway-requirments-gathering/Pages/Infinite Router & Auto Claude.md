---
type: Page
title: Infinite Router & Auto Claude
description: null
icon: null
createdAt: '2025-12-23T04:13:29.203Z'
creationDate: 2025-12-22 22:13
modificationDate: 2025-12-22 22:14
tags: []
coverImage: null
---

This is the critical bottleneck: **Quota fragmentation**. You have massive aggregate compute power across 10+ providers, but you are hitting the ceiling of *one* provider (Z.ai) because your tools are hard-coded to it.

To solve this, we will upgrade your Gateway to be an **"Infinite Rotation" Router**.

We will configure the gateway to pretend to be the Z.ai/Anthropic endpoint. You will point `claude-code` to your Gateway, and your Gateway will silently rotate between Z.ai, Kimi, Gemini, and Mistral in the background, effectively giving you an unlimited 24/7 quota.

### **The Solution: The "Infinite" Router Config**

We will use the **LiteLLM SDK** `Router` **class** inside your FastAPI app. This is more powerful than simple completions because it tracks "Requests Per Minute" (RPM) and automatically fails over when one provider rejects you.

#### **1. The Strategy: "Capability Tiering"**

We won't just round-robin randomly. We will group your keys into Tiers so the quality stays consistent.

- **Tier 1: "Hive Mind Intelligence" (High Reasoning)**

- *Use for:* Architecting, planning, complex debugging.

- *Providers:* Z.ai (GLM-4.6), Gemini 1.5 Pro, Kimi (Moonshot), Mistral Large 2, Claude 3.5 Sonnet (paid).

- **Tier 2: "Worker Drones" (High Speed/Volume)**

- *Use for:* Linting, writing boilerplate, tests, refactoring.

- *Providers:* Groq (Llama 3), Cerebras, Qwen-Code, Haiku.

---

### **2. The Implementation (**`gateway.py`**)**

Update your `gateway.py` to use the `Router`. This replaces the manual `completion` call with a smart load balancer.

```python
import os
import logging
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from litellm import Router
from pydantic import BaseModel
# --- 1. Define the Provider Matrix ---
# We map your various API keys to a single "Virtual Model" name.
# When you ask for "hive-mind-v1", it rotates through these.
model_list = [
    # --- Tier 1: The "Smart" Rotation (Z.ai alternatives) ---
    {
        "model_name": "hive-mind-v1", 
        "litellm_params": {
            "model": "openai/z-ai/glm-4.6", # Z.ai
            "api_key": os.environ["ZAI_API_KEY"],
            "api_base": "https://api.z.ai/v1" # Example base
        },
        "tpm": 100000, "rpm": 120 # Specific Z.ai limits
    },
    {
        "model_name": "hive-mind-v1",
        "litellm_params": {
            "model": "moonshot/moonshot-v1-128k", # Kimi
            "api_key": os.environ["MOONSHOT_API_KEY"]
        }
    },
    {
        "model_name": "hive-mind-v1",
        "litellm_params": {
            "model": "gemini/gemini-1.5-pro", # Google
            "api_key": os.environ["GEMINI_API_KEY"]
        }
    },
    {
        "model_name": "hive-mind-v1",
        "litellm_params": {
            "model": "mistral/mistral-large-latest", # Mistral
            "api_key": os.environ["MISTRAL_API_KEY"]
        }
    },
    
    # --- Tier 2: The "Speed" Rotation (Groq/Cerebras) ---
    # We use a different name "hive-speed-v1" for lower-stakes tasks
    {
        "model_name": "hive-speed-v1",
        "litellm_params": {
            "model": "groq/llama3-70b-8192",
            "api_key": os.environ["GROQ_API_KEY"]
        }
    },
    {
        "model_name": "hive-speed-v1",
        "litellm_params": {
            "model": "cerebras/llama3-70b-8192",
            "api_key": os.environ["CEREBRAS_API_KEY"]
        }
    }
]
# Initialize the Router
# routing_strategy="least-busy" helps avoid hitting the same provider instantly again
router = Router(
    model_list=model_list,
    routing_strategy="latency-based-routing-with-fallback", 
    set_verbose=True
)
app = FastAPI(title="Infinite Hive Gateway")
# --- 2. The Anthropic Compatibility Layer ---
# Claude Code expects an Anthropic-style endpoint (/v1/messages).
# LiteLLM handles the conversion from Anthropic Request -> OpenAI Provider automatically.
@app.post("/v1/messages")
async def anthropic_proxy(request: Request):
    try:
        data = await request.json()
        
        # Intercept the model name
        # If Claude Code asks for "claude-3-5-sonnet", we force-swap it to our rotation
        requested_model = data.get("model")
        
        # Force routing to our Hive Mind rotation
        # You can add logic here: if prompt is small, use 'hive-speed-v1'
        target_model = "hive-mind-v1" 
        # Forward to LiteLLM Router
        response = await router.acompletion(
            model=target_model,
            messages=data.get("messages"),
            stream=data.get("stream", False),
            temperature=data.get("temperature", 0.7),
            max_tokens=data.get("max_tokens", 4096)
        )
        if data.get("stream", False):
            return StreamingResponse(response, media_type="text/event-stream")
        else:
            return JSONResponse(content=response.model_dump())
    except Exception as e:
        print(f"Gateway Error: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)
```

---

### **3. Connecting** `claude-code` **to the Gateway**

Since you are using `claude-code` (via Hive Mind), you need to tell it to talk to `localhost:8000` instead of `anthropic.com` or `z.ai`.

**Method A: Environment Variables (Most likely to work with Z.ai builds)**
Since you mentioned using Z.ai's "Coding Plan" which supports Claude Code, Z.ai likely provides a specific `CLAUDE_BASE_URL` or `OPENAI_BASE_URL`. We will hijack that.

```bash
# In your terminal before running claude-flow
export ANTHROPIC_BASE_URL="http://localhost:8000/v1" 
export ANTHROPIC_API_KEY="sk-any-placeholder-key"
# Now run your flow
npx claude-flow hive-mind spawn "Refactor the backend"
```

**Method B: Config File (If using official** `claude-code`**)**
If `claude-code` ignores the env var, you might need to use the `config.json` usually found in `~/.claude/config.json` or similar, but the Environment Variable method is standard for the tools you listed.

---

### **4. Integrating Auto-Claude Features (Worktrees)**

You mentioned wanting **Auto-Claude's** worktree capability. This is **not** a gateway feature; it is an **Agent Skill**.

Auto-Claude works by creating a new `git worktree` for every task so it doesn't mess up your main branch. To bring this into **Claude Flow / Hive Mind**, you need to add a "Tool" (MCP) that the Hive Mind agents can use.

**Action Plan:**

1. **Create a simple MCP Server** (or a tool script) that exposes these functions:

- `create_worktree(branch_name)`: Runs `git worktree add ...`

- `cleanup_worktree(branch_name)`: Runs `git worktree remove ...`

- `auto_merge(source, target)`: Runs the merge logic.

1. **Inject this MCP** into your Hive Mind config.

**Example "Worktree Tool" for Hive Mind:**

```python
# Save as worktree_tool.py
import subprocess
def create_isolated_env(task_id):
    """Creates a git worktree for a specific agent task"""
    branch_name = f"agent-{task_id}"
    subprocess.run(["git", "branch", branch_name])
    subprocess.run(["git", "worktree", "add", f".worktrees/{branch_name}", branch_name])
    return f"Created isolated environment at .worktrees/{branch_name}"
```

When you initialize Claude Flow, make sure this tool is available. Now, when you say "fix the bug in parallel," the Hive Mind can call `create_isolated_env` and work safely without locking your main folder.

### **Summary of Next Steps**

1. **Deploy the Gateway:** Run the `gateway.py` above with all your API keys in the `.env` file.

2. **Point Claude Flow:** Set `export ANTHROPIC_BASE_URL="http://localhost:8000/v1"`

3. **Run Indefinitely:**

- Request 1 -> Z.ai (Success)

- Request 2 -> Z.ai (Limit Reached) -> **Gateway auto-swaps to Kimi** -> (Success)

- Request 3 -> **Gateway auto-swaps to Gemini** -> (Success)

This architecture effectively pools all your separate quotas into one massive "Meta-Quota."

