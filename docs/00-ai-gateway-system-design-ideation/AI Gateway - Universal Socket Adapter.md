---
type: Page
title: AI Gateway -> Universal Socket Adapter
description: null
icon: null
createdAt: '2026-01-05T14:59:25.688Z'
creationDate: 2026-01-05 08:59
modificationDate: 2026-01-05 09:00
tags: []
coverImage: null
---

# AI Gateway -> Universal Socket Adapter

Here is the **"Universal Socket" Adapter Class**.

This implementation uses the `litellm` library to abstract away the specific API providers. It effectively "tricks" the rest of your orchestration system into thinking it's talking to a single consistent interface, whether the backend is Claude 3.5 Sonnet, a local Llama 3 via Ollama, or DeepSeek via OpenRouter.

### 🛠️ The Adapter: `UniversalModelClient`

You can drop this file into your project as `model_client.py`.

```python
import os
from typing import List, Dict, Any, Optional, Generator
import litellm
from litellm import completion
# Suppress verbose litellm logging unless debugging
litellm.suppress_instrumentation = True
class UniversalModelClient:
    """
    Track 4: The Universal Socket.
    A model-agnostic adapter that standardizes interaction across any AI provider
    (Anthropic, OpenAI, Local/Ollama, OpenRouter, etc.) using LiteLLM.
    """
    def __init__(self, default_model: str = "claude-3-5-sonnet", api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        Initialize the client.
        
        Args:
            default_model (str): The model identifier (e.g., 'anthropic/claude-3-5-sonnet', 'ollama/llama3').
            api_key (str): Override API key. If None, looks for env vars (ANTHROPIC_API_KEY, OPENAI_API_KEY, etc.).
            base_url (str): Required for local inference (e.g., "http://localhost:11434" for Ollama).
        """
        self.default_model = default_model
        self.api_key = api_key
        self.base_url = base_url
    def generate(
        self, 
        messages: List[Dict[str, str]], 
        model: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 4096,
        json_mode: bool = False,
        stream: bool = False
    ) -> Any:
        """
        Standardized generation method. Handles the 'translation' between
        different provider requirements automatically.
        """
        target_model = model or self.default_model
        
        # Helper: Ensure formatting for specific providers if necessary
        # (LiteLLM handles most, but specific architectural tweaks go here)
        
        try:
            response = completion(
                model=target_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=self.api_key,
                base_url=self.base_url,
                response_format={"type": "json_object"} if json_mode else None,
                stream=stream
            )
            
            if stream:
                return self._handle_stream(response)
            
            return response.choices[0].message.content
        except Exception as e:
            # In a production orchestrator, you would hook into your Logging/ELF memory here
            print(f"❌ Model Error ({target_model}): {str(e)}")
            raise e
    def _handle_stream(self, response_stream) -> Generator[str, None, None]:
        """
        Yields clean text chunks from the stream, normalizing distinct provider deltas.
        """
        for chunk in response_stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content
    def switch_profile(self, profile: str):
        """
        Hot-swap capability for the 'Tiny Dancer' routing (Track 2).
        """
        if profile == "fast":
            self.default_model = "groq/llama3-70b-8192"
            self.base_url = None
        elif profile == "smart":
            self.default_model = "anthropic/claude-3-5-sonnet"
        elif profile == "local":
            self.default_model = "ollama/mistral"
            self.base_url = "http://localhost:11434"
        print(f"🔄 Switched to [{profile}] profile: {self.default_model}")
```

---

### 🔌 How to Implement This (The "Integration")

Here is how you use this adapter to achieve the functionality of the projects you analyzed.

#### Scenario A: The "Auto-Claude" Replacement (High Logic)

Instead of importing `anthropic`, you initialize this class. It behaves exactly like the high-level agent, but now you can point it at OpenRouter to save costs or access new models.

```python
# main_agent.py
from model_client import UniversalModelClient
# Initialize: Works with Anthropic API key in ENV automatically
client = UniversalModelClient(default_model="anthropic/claude-3-5-sonnet")
messages = [
    {"role": "system", "content": "You are a senior DevOps engineer planning a deployment."},
    {"role": "user", "content": "Create a plan to Dockerize this Next.js app."}
]
# Get the plan
plan = client.generate(messages, temperature=0.2)
print("📋 Agent Plan:\n", plan)
```

#### Scenario B: The "Local-First" Approach (Privacy/Offline)

This is critical for the open-source community. You can run the orchestrator entirely offline using Ollama.

```python
# Initialize for Local Ollama
# Ensure you ran `ollama run llama3` in your terminal first
local_client = UniversalModelClient(
    default_model="ollama/llama3", 
    base_url="http://localhost:11434"
)
# This call looks identical to the code, but runs 100% locally
code_snippet = local_client.generate(
    messages=[{"role": "user", "content": "Write a Python Hello World"}],
    max_tokens=100
)
print("💻 Local Code:\n", code_snippet)
```

#### Scenario C: The "Tiny Dancer" Router (Cost Optimization)

Implement the routing logic from `ruvector`/`ELF`. Use cheap models for easy tasks and expensive models for hard ones.

```python
client = UniversalModelClient()
# 1. Simple task? Switch to fast/cheap model
client.switch_profile("fast") 
summary = client.generate(messages=[...]) # Uses Llama 3 on Groq (super fast)
# 2. Complex Architecture? Switch to smart model
client.switch_profile("smart")
architecture = client.generate(messages=[...]) # Uses Claude 3.5 Sonnet
```

### 📦 Next Step for You

To make this functional immediately, you need the dependencies:
`pip install litellm`

