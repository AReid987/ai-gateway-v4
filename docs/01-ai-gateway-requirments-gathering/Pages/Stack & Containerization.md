---
type: Page
title: Stack & Containerization
description: null
icon: null
createdAt: '2025-12-23T04:09:08.011Z'
creationDate: 2025-12-22 22:09
modificationDate: 2025-12-22 22:09
tags: []
coverImage: null
---

This is a sophisticated architecture that effectively turns you into your own "AI Service Provider." By sitting in the middle, you control the routing, costs, and observability before the request ever hits a paid API.

Below is the complete implementation of your **Unified AI Gateway**. It combines the **Intelligent Routing** (Not Diamond concept), **Provider Abstraction** (LiteLLM), and **Observability** (Helicone/Portkey) into a single FastAPI service.

### **The Architecture**

1. **The Brain (Router):** A custom module that analyzes the prompt before sending. We will implement a "Complexity Router" (a simplified RoRF) that detects code/logic heaviness to choose between "Strong" models (Claude 3.5 Sonnet) and "Fast" models (GPT-4o-mini).

2. **The Engine (LiteLLM):** Handles the API calls, standardization, automatic retries, and fallbacks.

3. **The Observer (Helicone):** Captures every request/response asynchronously for logging and evaluation.

---

### **1. The Gateway Code (**`gateway.py`**)**

Save this code to a file named `gateway.py`.

```python
import os
import time
import re
import logging
from typing import List, Optional, Dict, Any, Union
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
import litellm
from litellm import completion
# --- Configuration & Observability ---
# 1. Integrate Helicone/Portkey via LiteLLM Callbacks
# This automatically logs all requests to your Observability Provider
litellm.success_callback = ["helicone"] 
litellm.failure_callback = ["helicone"]
# Ensure you have these ENV variables set:
# HELICONE_API_KEY=sk-...
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-...
# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AI_Gateway")
app = FastAPI(title="OmniGateway: The Hive Mind Router")
# --- 2. The 'Not Diamond' Layer: Intelligent Router ---
class IntelligentRouter:
    """
    Recreates the logic of 'Not Diamond'.
    Analyzes the prompt to decide if it needs a 'Smart' model or a 'Fast' model.
    """
    def __init__(self):
        # Define model tiers
        self.strong_models = ["anthropic/claude-3-5-sonnet-20240620", "openai/gpt-4o"]
        self.fast_models = ["openai/gpt-4o-mini", "groq/llama3-70b-8192"]
        
        # Regex patterns that imply complexity (Code, Math, Reasoning)
        self.complex_patterns = [
            r"def\s+", r"class\s+", r"import\s+", r"function", # Coding
            r"solve", r"calculate", r"equation", # Math
            r"analyze", r"compare", r"strategy", # Reasoning
            r"json", r"xml", r"sql" # Structured Data
        ]
    def analyze_complexity(self, messages: List[Dict[str, str]]) -> float:
        """
        Returns a complexity score between 0.0 and 1.0.
        Real RoRF uses a Random Forest Classifier here. We use a heuristic proxy.
        """
        full_text = " ".join([str(m.get("content", "")) for m in messages]).lower()
        
        score = 0.0
        # Factor 1: Length (Longer contexts often need smarter models)
        if len(full_text) > 2000: score += 0.3
        if len(full_text) > 8000: score += 0.3
        
        # Factor 2: Key Terms
        matches = 0
        for pattern in self.complex_patterns:
            if re.search(pattern, full_text):
                matches += 1
        
        score += (matches * 0.1)
        return min(score, 1.0)
    def route(self, messages: List[Dict[str, str]], requested_model: str = None) -> Dict[str, Any]:
        # If client specifically requests a routing mode (e.g., "router-auto"), we intervene.
        # Otherwise, we might just pass through the requested model.
        
        complexity_score = self.analyze_complexity(messages)
        
        # Threshold: 0.5 (Adjust based on your preference)
        if complexity_score >= 0.5:
            decision = "strong"
            primary = self.strong_models[0]
            fallbacks = self.strong_models[1:] + self.fast_models
        else:
            decision = "fast"
            primary = self.fast_models[0]
            fallbacks = self.fast_models[1:] + self.strong_models
        return {
            "decision": decision,
            "score": complexity_score,
            "primary": primary,
            "fallbacks": fallbacks
        }
router = IntelligentRouter()
# --- 3. API Schemas (OpenAI Compatible) ---
class ChatMessage(BaseModel):
    role: str
    content: Union[str, List[Any]] # Handles text and multimodal
class ChatCompletionRequest(BaseModel):
    model: str = "router-auto" # Default to our router
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False
    max_tokens: Optional[int] = None
    tools: Optional[List[Any]] = None
    tool_choice: Optional[Any] = None
# --- 4. The Gateway Endpoint ---
@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    try:
        start_time = time.time()
        
        # Step A: Routing Logic
        # We only route if the model is generic or explicitly asks for routing
        route_info = router.route([m.dict() for m in request.messages])
        
        selected_model = route_info["primary"]
        fallback_models = route_info["fallbacks"]
        
        # Step B: Prepare Metadata for Helicone/Portkey
        # This will appear in your observability dashboard as custom properties
        metadata = {
            "router_mode": route_info["decision"],
            "complexity_score": route_info["score"],
            "requested_client_model": request.model,
            "gateway_latency": 0 # Placeholder
        }
        logger.info(f"🔀 Routing: Score {route_info['score']} -> Selected {selected_model}")
        # Step C: Execution via LiteLLM
        # This handles the API call to OpenAI/Anthropic/Groq etc.
        response = completion(
            model=selected_model,
            messages=[m.dict() for m in request.messages],
            fallbacks=fallback_models, # Automatic Fallbacks (LiteLLM feature)
            temperature=request.temperature,
            stream=request.stream,
            max_tokens=request.max_tokens,
            tools=request.tools,
            tool_choice=request.tool_choice,
            metadata=metadata # Logs to Helicone
        )
        # Step D: Response Handling (Stream vs Block)
        if request.stream:
            return StreamingResponse(response, media_type="text/event-stream")
        else:
            return JSONResponse(content=response.json())
    except Exception as e:
        logger.error(f"Gateway Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
if __name__ == "__main__":
    import uvicorn
    # Run on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

### **2. Setup & Installation**

**Install Dependencies:**

```bash
pip install fastapi uvicorn litellm
```

**Set Environment Variables (Mac/Linux):**

```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-..."
# Log into Helicone to get this key:
export HELICONE_API_KEY="sk-helicone-..."
```

**Run the Gateway:**

```bash
python gateway.py
```

*Your gateway is now running at `http://localhost:8000/v1*`

---

### **3. Integrating Your Clients**

Now you point your "Hive Mind" tools to your local gateway instead of the real OpenAI/Anthropic APIs.

#### **A. AutoGen (AG2)**

AutoGen allows you to define a `base_url`.

```python
config_list = [
    {
        "model": "router-auto", # The gateway ignores this name and routes intelligently
        "base_url": "http://localhost:8000/v1",
        "api_key": "sk-placeholder", # Key is handled by gateway env vars
        "price": [0, 0] # Optional: Prevent AutoGen from calculating costs locally
    }
]
agent = AssistantAgent("smart_coder", llm_config={"config_list": config_list})
```

#### **B. LangChain / LangGraph**

Use the `ChatOpenAI` class (even for Anthropic models) because your Gateway exposes an OpenAI-compatible interface.

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(
    base_url="http://localhost:8000/v1",
    api_key="sk-placeholder",
    model="router-auto"
)
# This request will be analyzed, routed to Claude/GPT, and logged to Helicone
llm.invoke("Write a Python script to calculate Fibonacci sequence.")
```

#### **C. Claude Code / Claude Flow**

If you are using the CLI `claude-code` or `claude-flow` which utilizes the Anthropic SDK, you generally need to force it to use a custom base URL.

If the tool accepts an OpenAI-compatible endpoint (many "Agentic" tools do):

```bash
export OPENAI_BASE_URL="http://localhost:8000/v1"
export OPENAI_API_KEY="sk-placeholder"
```

If the tool strictly requires the **Anthropic SDK**:
LiteLLM is OpenAI-format by default. To support native Anthropic clients, you would need to add a translation layer or run LiteLLM in proxy mode directly. However, most modern tools (like LangGraph and AutoGen) support the OpenAI standard format natively.

---

### **4. Advanced: Recreating "RoRF" (The Random Forest)**

The code above uses a heuristic (keyword matching). To fully recreate the "Not Diamond RoRF" experience:

1. **Gather Data:** Export your logs from Helicone. You will have prompts and the models that succeeded.

2. **Train a Model:**

- Use `sentence-transformers` to turn prompts into vectors (embeddings).

- Train a `RandomForestClassifier` (sklearn) where X = prompt_vector and Y = best_performing_model.

1. **Update** `gateway.py`**:**

- Load the model using `joblib`.

- In `analyze_complexity`, generate the embedding for the incoming prompt and run `classifier.predict()`.

This architecture gives you the **"God Mode"** view of your AI traffic. You can swap providers, change routing logic, and audit every single agent thought process from one dashboard.

