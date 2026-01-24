---
type: Page
title: Meta Gateway
description: null
icon: null
createdAt: '2025-12-20T02:45:41.510Z'
creationDate: 2025-12-19 20:45
modificationDate: 2026-01-11 22:30
tags: []
coverImage: null
---

## **"Meta-Gateway"**: 

A custom control plane that sits above the raw providers, handling the logic of *who* does the work before the work is even sent.

### **LiteLLM** 

**The execution engine** inside your custom FastAPI app

### **Intelligent Routing Layer** 

(the "Not Diamond" part) 

### **Helicone/Portkey**

Visualization/logging layer.

Blueprint and Implementation plan to build the **Unified AI Gateway**.

---

### **1. The Architecture**

FastAPI service exposes an OpenAI-compatible endpoint (`/v1/chat/completions`). 

This ensures immediate compatibility with LangChain, AutoGen, and Claude Code.

### **The Interface:** 

- FastAPI (OpenAI Standard).

### **The Brain (Router):** 

- A custom Python module implementing routing logic (starting with logic-based, moving to ML/RoRF).

### **The Muscle (Execution):** 

- `litellm` (Python SDK) to handle the actual API calls, standardization, retries, and fallbacks.

### **The Memory (Observability):** 

- Async callbacks to Helicone or Portkey for logging/tracing.

### **2. Implementation Strategy**

We will combine the features as follows:

### **From LiteLLM:** 

- We take the *normalization* (standardizing inputs/outputs) and *provider handling* (infinite providers).

### **From Not Diamond:** 

- We implement the *routing logic* (analyzing the prompt before sending).

### **From Helicone/Portkey:** 

- We use their *collectors* for observability (sending logs to their dashboards).

### 3. The Code: `gateway.py**`

Functional prototype. 

It accepts a request, analyzes the complexity (The "Intelligent Router"), selects a model, handles fallbacks, and logs everything.

**Prerequisites:**

```bash
pdm add install fastapi uvicorn litellm numpy scikit-learn
```

**The Application:**

```python
import os
import time
import random
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
import litellm
from litellm import completion, embedding
# --- Configuration & Secrets ---
# In production, use standard env vars (OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.)
# os.environ["HELICONE_API_KEY"] = "sk-..." 
app = FastAPI(title="OmniGateway: The Hive Mind Router")
# --- 1. The "Not Diamond" Layer: Intelligent Router ---
class IntelligentRouter:
    def __init__(self):
        # In the future, load your Random Forest model here (RoRF)
        # self.model = load_model("router_v1.pkl")
        pass
    def analyze_complexity(self, messages: List[Dict[str, str]]) -> str:
        """
        Analyze prompt complexity.
        Simple Heuristic V1: Length + Code keywords.
        Future V2: Embedding similarity or ML Classifier.
        """
        full_text = " ".join([m.get("content", "") for m in messages]).lower()
        
        # Heuristic: Code heavy?
        code_indicators = ["def ", "class ", "function", "code", "json", "xml", "react"]
        score = sum(1 for word in code_indicators if word in full_text)
        
        # Heuristic: Length
        if len(full_text) > 4000 or score > 2:
            return "complex"
        return "simple"
    def route(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Decides which model/provider to use based on analysis.
        """
        complexity = self.analyze_complexity(messages)
        
        if complexity == "complex":
            # Hard task -> Strongest Models with Fallbacks
            return {
                "model_group": "smart-tier",
                "primary": "claude-3-5-sonnet-20240620",
                "fallbacks": ["gpt-4o", "gemini-1.5-pro"]
            }
        else:
            # Simple task -> Fast/Cheap Models
            return {
                "model_group": "fast-tier",
                "primary": "gpt-4o-mini",
                "fallbacks": ["claude-3-haiku-20240307", "groq/llama3-70b-8192"]
            }
router = IntelligentRouter()
# --- 2. The "Helicone/Portkey" Layer: Observability ---
# LiteLLM allows defining success/failure callbacks globally.
# This sends data to Helicone/Portkey without dirtying your main logic.
litellm.success_callback = ["helicone", "portkey"]
litellm.failure_callback = ["helicone", "portkey"]
# If you use Helicone, you often just change the base URL, but using callbacks 
# allows you to use MULTIPLE observers simultaneously.

# --- 3. The "LiteLLM" Layer: Execution & Fallbacks ---
class ChatCompletionRequest(BaseModel):
    messages: List[Dict[str, str]]
    model: Optional[str] = None # Optional, because we might override it
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False
    # Add other OpenAI params as needed

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    try:
        # Step A: Intelligent Routing
        # If the user didn't force a model, or if we want to override it:
        route_decision = router.route(request.messages)
        
        selected_model = route_decision["primary"]
        fallback_models = route_decision["fallbacks"]
        
        # Metadata for Observability (visible in Helicone/Portkey)
        metadata = {
            "router_decision": route_decision["model_group"],
            "router_complexity": router.analyze_complexity(request.messages),
            "client_requested_model": request.model
        }
        print(f"🔀 Routing Request: {metadata['router_complexity']} task -> {selected_model}")
        # Step B: Execution with LiteLLM
        # LiteLLM handles the translation to Anthropic/Google/OpenAI formats automatically.
        response = completion(
            model=selected_model,
            messages=request.messages,
            fallbacks=fallback_models, # Automatic Retry/Fallback logic
            temperature=request.temperature,
            stream=request.stream,
            metadata=metadata
        )
        # Step C: Response Handling
        if request.stream:
            return StreamingResponse(response, media_type="text/event-stream")
        else:
            return JSONResponse(content=response.json())
    except Exception as e:
        # Global Error Handling
        print(f"CRITICAL FAILURE: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
      
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### **4. Key Features Breakdown**

#### **A. Intelligent Routing (Recreating Not Diamond)**

In the code above, the `IntelligentRouter` class is your playground.

- **Stage 1 (Heuristic):** Use the regex logic provided (checking for "code" keywords or length).

- **Stage 2 (Semantic):** Use a fast embedding model (like `all-MiniLM-L6-v2` running locally). Embed the incoming prompt and compare it to a database of "hard prompts." If cosine similarity is high, route to Claude 3.5 Sonnet.

- **Stage 3 (Machine Learning/RoRF):** Train a `scikit-learn` Random Forest classifier.

- *Features:* Prompt length, Perplexity (calculated by a small local model), Number of turns in conversation.

- *Target:* Which model gave the best acceptance rate?

- Load this `.pkl` file in `__init__` and predict the model in real-time.

#### **B. Observability (Helicone/Portkey Integration)**

You don't need to build a dashboard. By setting `litellm.success_callback = ["helicone"]`, LiteLLM automatically forwards the request/response logs to Helicone.

- **Setup:**

- Set `HELICONE_API_KEY` in environment variables.

- Set `PORTKEY_API_KEY` if you want redundancy.

- **Custom Tags:** The `metadata` dictionary passed to `completion()` will appear in your Helicone dashboard as custom properties. This allows you to filter logs by "router_decision" to see if your router is working well.

#### **C. Infinite Providers & Fallbacks**

LiteLLM abstract this away. You can route to:

- `openai/gpt-4o`

- `anthropic/claude-3-5-sonnet`

- `ollama/llama3`

- `azure/gpt-4`

- `vertex_ai/gemini-pro`

The `fallbacks` list in the `completion` call ensures that if the primary provider (e.g., Anthropic) is down or rate-limited, it automatically retries with the next one (e.g., OpenAI) without your code crashing.

### **5. Integration with Your Stack**

Since your Gateway exposes `/v1/chat/completions`, you can point your tools to it easily.

**LangChain / LangGraph:**

```python
from langchain_openai import ChatOpenAI
# Point to YOUR Gateway
llm = ChatOpenAI(
    base_url="http://localhost:8000/v1",
    api_key="sk-any-key", # The gateway handles real keys internally
    model="router-auto" # This name doesn't matter, your gateway logic overrides it
)
llm.invoke("Write a python script to scrape google.")
```

**AutoGen (AG2):**

```python
config_list = [
    {
        "model": "router-auto",
        "base_url": "http://localhost:8000/v1",
        "api_key": "sk-placeholder"
    }
]
agent = AssistantAgent("coder", llm_config={"config_list": config_list})
```

**Claude Code Hive-Mind:**
If "Claude Code" allows setting a custom `base_url` (often via environment variable `OPENAI_BASE_URL` or similar config), point it to `http://localhost:8000/v1`. If it strictly requires Anthropic format, LiteLLM can technically serve Anthropic format too, but keeping everything OpenAI-standard is usually easier for compatibility.

### **Next Steps to "Enterprise-Grade"**

1. **Cache Layer:** Enable Redis caching in LiteLLM:

```python
from litellm.caching import Cache
litellm.cache = Cache(type="redis", host="localhost", port=6379)
```

1. **Prompt Management:** Use the `metadata` field to tag which "Prompt ID" generated the request, then view performance in Portkey/Helicone.

2. **Evaluations:** Since you are logging to Helicone, you can use their "Experiments" feature to run evaluations on the logs your gateway pushes.

This is a classic "build vs. buy" architectural decision. Since you are building a custom **"Hive Mind"** router with specific logic (analyzing prompts to choose models), the choice is clear.

---

### **The Decision: Use the LiteLLM Python SDK**

You should use the **LiteLLM Python SDK** embedded directly inside your FastAPI application.

### **Why?**

#### **You** ***are*** **building the Proxy:** 

- Your FastAPI app (`gateway.py`) **is** the gateway. If you use the LiteLLM Proxy Server, you would be chaining two gateways together (Your App → LiteLLM Proxy → Providers). This adds latency and complexity.

#### **Granular Control:** 

- The "Not Diamond" routing logic you want to build (analyzing prompt complexity, checking for code keywords) needs to happen *before* the request is sent. The SDK allows you to write this logic in Python and then pass the result to `litellm.completion()`.

#### **Observability:** 

- You can still use Helicone/Portkey. The SDK supports the exact same callback system as the Proxy.

---

### **1. The Architecture**

1. **Client:** Sends request to your FastAPI endpoint.

2. **Intelligent Router (Custom):** Your Python logic decides "Claude 3.5" or "GPT-4o-mini".

3. **LiteLLM SDK:** Executes the request, handles auth, retries, and standardizes the response.

4. **Helicone:** Logs the data via the SDK callback.

---

### **2. Dockerizing with FastAPI CLI**

You are correct to use the new `fastapi-cli`. It is production-ready and simplifies the entry point.

**Directory Structure:**

```text
/my-gateway
├── app/
│   ├── __init__.py
│   ├── main.py       # Your gateway code (from previous message)
│   └── router.py     # Your Not Diamond logic
├── Dockerfile
├── docker-compose.yaml
└── requirements.txt
```

**Dockerfile:**

```dockerfile
# Use official lightweight Python image
FROM python:3.11-slim
# Set working directory
WORKDIR /app
# Install dependencies
# We copy requirements first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Copy the rest of the application code
COPY ./app ./app
# Expose the port
EXPOSE 8000
# Use FastAPI CLI to run the app
# "app.main:app" assumes your file is app/main.py and instance is 'app'
# --host 0.0.0.0 is crucial for Docker networking
CMD ["fastapi", "run", "app/main.py", "--port", "8000", "--host", "0.0.0.0"]
```

**docker-compose.yaml:**

```yaml
services:
  gateway:
    build: .
    container_name: hive-mind-gateway
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - HELICONE_API_KEY=${HELICONE_API_KEY}
      # LiteLLM specific settings
      - LITELLM_LOG="DEBUG" 
    volumes:
      # Mount code for hot-reloading during development
      - ./app:/app/app
    command: ["fastapi", "dev", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
```

**requirements.txt:**

```text
fastapi[standard]  # Includes fastapi-cli
litellm
numpy             # For your future ML router
scikit-learn      # For your future ML router
uvicorn
```

---

### **3. Future-Proofing: MLE-STAR & Abstract Routing**

You mentioned **Google MLE-STAR**. This is a cutting-edge agentic workflow (released ~August 2025) that uses search and "ablation studies" to automatically refine ML models.

- **Current State (Manual):** You write `if "code" in prompt: use_claude()`.

- **Next State (Scikit-Learn):** You train a Random Forest on your Helicone logs.

- **Future State (MLE-STAR / Agentic):** You don't write the router at all. You set up an agent (using your Hive Mind) that:

1. Downloads your last 1,000 logs from Helicone.

2. "Searches" for the best routing architectures.

3. Writes the `router.py` code for you.

4. Tests it against a validation set.

5. Deploys the new router to your Docker container automatically.

By using the **SDK** approach now, you leave the door open for this. Your `router.py` is just a module that can be hot-swapped or rewritten by an AI agent later without tearing down your entire infrastructure.

This video from Google Cloud Tech is relevant because it demonstrates how to connect an AI agent to a cloud-hosted LLM using LiteLLM, which aligns with your goal of creating a gateway for your agents. 

[Connecting your AI agent to a cloud hosted LLM](https://www.youtube.com/watch?v=UOsbFesKqDg)
