---
type: Page
title: AI Gateway v4
description: null
icon: null
createdAt: '2025-12-03T12:57:52.440Z'
creationDate: 2025-12-03 06:57
modificationDate: 2025-12-22 21:56
tags: []
coverImage: null
---

### **Agent: Winston (Architect)** 🏗️

Hello, Reid. I understand the bottleneck. You're hitting the 120 requests/5h limit on Z.ai because `claude-flow` Hive Mind is chatty, and you need a unified gateway to aggregate your diverse provider quotas (OpenRouter, Gemini, Mistral, Groq, Cerebras, etc.) into a single OpenAI-compatible endpoint.

**The Solution: Local LiteLLM Proxy with Tiered Routing**

We don't need a SaaS middleman like Portkey or Helicone for a local dev environment (though they are great). A local **LiteLLM Proxy** running via Docker is the industry standard for this. It natively handles the `openai_api_base` requirement for `claude-flow`, supports all your providers, and allows us to define "virtual models" that route traffic based on your rules.

Here is the architecture I recommend:

### **1. The Configuration Strategy**

We will define two main "Virtual Models" for `claude-flow` to use:

1. `hive-architect` **(Complex):** Maps to Z.ai GLM-4.6 and Gemini 1.5 Pro. High intelligence, larger context.

2. `hive-worker` **(Fast/Subtask):** Maps to Groq, Cerebras, and OpenRouter (Flash/Haiku). High speed, lower cost, massive rate limits.

We will use LiteLLM's `model_group` feature to load balance between Z.ai and Gemini 1.5 Pro to effectively **double your high-intelligence quota**.

### **2. Implementation Steps**

#### **Step A: Create the** `litellm_config.yaml`

Save this file in a dedicated directory (e.g., `~/ai-gateway/config.yaml`).

```yaml
model_list:
  # --- TIER 1: HIGH INTELLIGENCE (Architect/Queen) ---
  # Primary: Z.ai GLM-4.6 (120 req/5h)
  - model_name: hive-architect
    litellm_params:
      model: openai/glm-4
      api_base: https://open.bigmodel.cn/api/paas/v4/
      api_key: os.environ/ZAI_API_KEY
      rpm: 24 # Conservative rate limit (120/5h approx)
      timeout: 120
  # Fallback/Load Balance: Gemini 1.5 Pro (High capacity)
  - model_name: hive-architect
    litellm_params:
      model: gemini/gemini-1.5-pro-latest
      api_key: os.environ/GEMINI_API_KEY
      rpm: 60
  # Fallback 2: OpenRouter (Claude 3.5 Sonnet/Opus as ultimate backup)
  - model_name: hive-architect
    litellm_params:
      model: openrouter/anthropic/claude-3.5-sonnet
      api_key: os.environ/OPENROUTER_API_KEY
  # --- TIER 2: HIGH SPEED (Workers/Subtasks) ---
  # Primary: Groq Llama 3 (Insanely fast, strict limits)
  - model_name: hive-worker
    litellm_params:
      model: groq/llama3-70b-8192
      api_key: os.environ/GROQ_API_KEY
      rpm: 30
  # Fallback: Cerebras (Fast)
  - model_name: hive-worker
    litellm_params:
      model: cerebras/llama3.1-70b
      api_key: os.environ/CEREBRAS_API_KEY
  # Fallback: Mistral
  - model_name: hive-worker
    litellm_params:
      model: mistral/mistral-large-latest
      api_key: os.environ/MISTRAL_API_KEY
router_settings:
  routing_strategy: usage-based-routing-v2 # Routes to least busy/available provider
  redis_host: redis
  redis_port: 6379
  enable_pre_call_check: true # Checks context window limits before sending
general_settings:
  master_key: sk-my-local-gateway-key # You will use this in Claude Flow
```

#### **Step B: The Docker Compose Stack**

Create a `docker-compose.yaml` in the same folder to run LiteLLM and Redis (for tracking usage/rate limits).

```yaml
services:
  litellm:
    image: ghcr.io/berriai/litellm:main-latest
    ports:
      - "4000:4000"
    volumes:
      - ./config.yaml:/app/config.yaml
    environment:
      - ZAI_API_KEY=${ZAI_API_KEY}
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - GROQ_API_KEY=${GROQ_API_KEY}
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - CEREBRAS_API_KEY=${CEREBRAS_API_KEY}
      - MISTRAL_API_KEY=${MISTRAL_API_KEY}
      - LITELLM_MASTER_KEY=sk-my-local-gateway-key
    command: [ "--config", "/app/config.yaml", "--detailed_debug" ]
    depends_on:
      - redis
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

#### **Step C: Configure Claude Flow**

You need to point `claude-flow` (or `claude-code`) to your local gateway.

1. **Start the Gateway:**

    ```bash
    export ZAI_API_KEY="your_key"
    # ... export other keys ...
    docker-compose up -d
    ```

2. **Configure Environment:**
In your shell (or `.env` for `claude-flow`):

    ```bash
    # Point to local LiteLLM
    export OPENAI_BASE_URL="http://localhost:4000"
    export OPENAI_API_KEY="sk-my-local-gateway-key"
    # If using Claude Code specifically with non-Anthropic models:
    export ANTHROPIC_BASE_URL="http://localhost:4000"
    export ANTHROPIC_API_KEY="sk-my-local-gateway-key"
    ```

3. **Run Hive Mind:**
When you initialize your swarm or agent in `claude-flow`, specify the model mapping.

    - For complex agents (Architect/Queen), use model: `hive-architect`

    - For simple agents (Coder/Tester), use model: `hive-worker`

### **Why this solves your problem:**

1. **Unified Quota:** When Z.ai hits the 120 limit, LiteLLM automatically detects the 429 error (or tracks the RPM count) and seamlessly routes the *next* request to Gemini Pro. You won't even notice the switch.

2. **Task Routing:** By using `hive-worker` for smaller tasks, you save your precious "smart" Z.ai/Gemini quota for the hard stuff.

3. **Global:** Any tool on your Mac (Cursor, VS Code, terminal) that accepts an OpenAI Base URL can now use this gateway.

