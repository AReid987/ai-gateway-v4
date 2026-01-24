---
type: Page
title: AI Gateway Ideation No 2
description: null
icon: null
createdAt: '2025-12-01T12:11:14.427Z'
creationDate: 2025-12-01 06:11
modificationDate: 2025-12-01 06:23
tags: []
coverImage: null
---

---

### **Core Strategy: Start Simple, Then Evolve**

You **do not need to train models from scratch**. 

Your use cases (web automation agents) require **fine-tuning** and **orchestration**, 

not foundational model training. 

The process is primarily **MLOps + Agent Frameworks** first; self-learning is a later optimization.

---

## **1. Architecture: The "Edge-First Fallback" Pattern**

Your goal is **$0 inference** for 80% of tasks, not 100%. The pattern:

```python
# Pseudocode for your orchestrator
def process_task(user_request):
    # 1. Try edge model first (cost: $0)
    result, confidence = edge_model.generate_with_uncertainty(user_request)
    
    if confidence > 0.85:
        return result
    elif complexity_score(user_request) < MEDIUM:
        # 2. Try SLM swarm on Intel MBPs (cost: electricity)
        parallel_results = swarm_distribute(user_request, slm_models)
        if consensus_reached(parallel_results):
            return merged_result
    else:
        # 3. Fallback to cloud (use free tier hours for complex reasoning)
        return cloud_llm.generate(user_request)
```

### **Your Hardware Mapping:**

#### **MacBook M1 Pro**: 

- Primary edge node. 

- Run **Gemini Nano** (via Android Studio ML Bindings)

    - or **Gemma 3 1B/4B** quantized to 4-bit. 

- Handles ~80% of simple automation tasks.

#### **3x Intel MBPs**: 

- Docker Swarm nodes for **parallel SLM inference** (swarm pattern). 

- Run **Nexa SDK** or **Ollama** with **Phi-3.5-mini** (3.8B, excellent for tool use) and **Qwen2.5-7B**. 

- They'll draw 60-100W each—budget ~$20-30/month electricity if running 24/7.

#### **Tailscale**: 

- Perfect for secure inter-node communication. Use it for service discovery.

---

## **2. Model Selection: Start With These 3**

Don't spread thin. Pick one per tier:

| Tier               | Model                                    | Why                                                     | Your Hardware          |
| :----------------- | :--------------------------------------- | :------------------------------------------------------ | :--------------------- |
| **Ultra-Edge**     | **Gemini Nano** (via MediaPipe/AICore)   | 1.8B, ~40ms latency on M1, built for edge               | M1 Pro                 |
| **SLM Swarm**      | **Phi-3.5-mini-instruct** (3.8B)         | Best-in-class for tool use/function calling, Apache 2.0 | Intel MBPs             |
| **Cloud Fallback** | **Mixtral 8x7B** or **Claude 3.5 Haiku** | Complex reasoning, use free tiers                       | Modal/Lightning/Kaggle |

#### **Skip for now**: 

- Gemma 3 (good but larger), Liquid AI (not open yet), MLC 

    (low-level, unnecessary complexity). 

Use **Ollama** as your unified runtime—it's mature and handles quantization automatically.

---

## **3. The Process: MLOps First, Self-Learning Later**

### **Phase 1: Baseline System (Weeks 1-3)**

#### **No training needed.** 

Use **prompt engineering + RAG + function calling**.

### **MLOps Workflow:**

#### **Data Collection**: 

- Record 50-100 examples of your target tasks (survey filling, checkout flows). 

- Use **browser automation** (Playwright) to capture DOM states + human actions.

#### **Evaluation Set**: 

- Create a JSONL file with `{task_prompt, expected_actions[]}` for benchmarking.

#### **Prompt Engineering**: 

- Available tools (click, type, extract_text)

- Current DOM snapshot (pruned to interactive elements)

- Previous action history

- Output format: `{"confidence": 0.0-1.0, "actions": [...]}`

1. Write structured prompts for each SLM that include:

#### **Orchestrator Logic**: 

- Build a **lightweight router** (FastAPI service) that runs on your M1 Pro. 

- It uses **embedding similarity** (thenlper/gte-small, 1.5B runs on M1) to match tasks to the right tier.

#### **Cost at this stage**: 

$0 inference, just dev time.

### **Phase 2: SLM Specialization (Weeks 4-6)**

- **Fine-tune, don't train.** Use your free GPU tiers here.

#### **Data Augmentation**: 

- Take your 100 examples → generate 1000 variations with a cloud LLM 

    (use Modal's free tier). 

- Variations = different survey layouts, store UIs, form field orderings.

#### **Fine-tuning**:

#### **Target**: 

- Phi-3.5-mini on your free GPU hours

#### **Framework**: 

- **Unsloth** (4x faster, less memory) or **Axolotl**

#### **Dataset**: 

- Conversational format with tool calls: 

    `<|user|>Task: fill survey\nDOM: ...\n<|assistant|>{"actions": [...]}`

#### **Quantization**: 

- LoRA adapters, 4-bit QLoRA. Train on cloud, merge, deploy back to edge.

#### **Evaluation**: 

- Run automated evals on your Intel MBP swarm nightly. 

- Track **task success rate**, **token cost**, **latency**.

#### **Cost**: 

- Free GPU hours cover this. 

- Fine-tuned Phi-3.5-mini-qlora will be ~2.5G

- fits easily on your Intel MBPs.

## **Phase 3: Self-Learning Framework (Optional, Month 2+)**

Only pursue if Phase 2 plateau <90% success rate. 

This is **research-level complexity**.

### **Approach: DPO + Active Learning**

#### **DPO (Direct Preference Optimization)**: 

- When your system completes a task, have a human (or cloud LLM judge) rate success. 

- Log `(prompt, winning_action_sequence, losing_action_sequence)`.

**Active Learning**: 

- Collect high-uncertainty tasks (confidence 0.5-0.7) into a buffer. 

- Weekly, label top 50 and fine-tune LoRA adapters incrementally.

#### **Online Learning**: 

- Not feasible for SLMs—they destabilize. Stick to offline DPO.

**Avoid**: 

- Reinforcement Learning from scratch (PPO)—overkill and unstable at this scale.

---

## **4. Your Use Cases: Agent Implementation**

### **Market Research Survey Agent**

#### **Challenge**: 

- Surveys have anti-bot detection (CAPTCHA, mouse movement analysis, fingerprinting).

#### **Solution**:

#### **Edge Model (M1 Pro)**: 

- Generates survey answers from user profile (age, preferences). 

- This is deterministic, privacy-preserving.

#### **Intel MBP Swarm**: Runs **2 parallel browser contexts**:

- One with Playwright's `headless=False` + **human-like mouse movements** (bezier curves, random delays).

- Another extracting DOM for the SLM to reason about field mapping.

#### **Cloud Fallback**: 

- Only for CAPTCHA solving or complex logic puzzles. 

- Use **Modal** with a stealth browser image.

#### **Data for Fine-tuning**: 

- Record 100+ surveys. 

- The key is **DOM element mapping**, not just Q&A. 

- Your dataset should teach the model: 

    > "Given a DOM with `//input[@id='q1']`, generate the answer from user profile key `'age'`."

### **Cross-Store Shopping Agent**

**Challenge**: Real-time inventory checks, dynamic pricing, different checkout flows.

**Solution**:

1. **Edge Cache**: M1 Pro runs a **SQLite vector DB** with cached product pages (embedding: gte-small). Checks inventory locally first.

2. **Swarm Parallelism**: Each Intel MBP takes 1-2 stores:

    - SLM extracts **inventory status** and **price** from DOM

    - Creates a **unified cart JSON**

3. **Orchestrator (M1 Pro)**: Compares results, selects best option, generates final checkout actions.

**Cost Optimization**: Inventory checks are 99% edge. Only payment gateway steps might need cloud for PCI compliance (but that's separate).

---

## **5. Docker Swarm + Tailscale Setup**

```yaml
# docker-compose.yml for Intel MBPs
services:
  ollama-phi35:
    image: ollama/ollama
    deploy:
      replicas: 3  # One per Intel MBP
      resources:
        limits:
          memory: 8G
    environment:
      - OLLAMA_MODELS=/models
    volumes:
      - /path/to/qlora-adapters:/models
    networks:
      - tailscale
  agent-router:
    image: your-fastapi-router
    environment:
      - EDGE_MODEL_ENDPOINT=http://m1-pro.local:11434
      - SLM_ENDPOINTS=http://mbp1:11434,http://mbp2:11434,http://mbp3:11434
      - CLOUD_FALLBACK=modal
    networks:
      - tailscale
networks:
  tailscale:
    external: true
```

**Tailscale Magic**: Use `tailscale serve` to expose each MBP's Ollama API securely without opening ports.

---

## **6. Cost Reality Check**

| Component                       | Monthly Cost | Notes                                 |
| :------------------------------ | :----------- | :------------------------------------ |
| **Inference**                   | $0           | Edge + free tiers                     |
| **Electricity (3x Intel MBPs)** | ~$25         | At $0.15/kWh, 80W avg                 |
| **Modal/Lightning free tier**   | $0           | 30-40 hrs/week is plenty for fallback |
| **Storage**                     | $0           | Local only                            |

**Break-even**: If you're currently spending >$30/month on cloud inference, this pays for itself.

---

## **Actionable Next Steps (This Week)**

### **Day 1-2**: 

Install Ollama on M1 Pro. Run `ollama run phi3.5:3.8b-mini-instruct-q4_0`. Test simple function calling.

1. **Day 3-4**:

    - Record 5 examples of a simple survey (e.g., Google Form) with Playwright. Save DOM snapshots + actions.

2. **Day 5-7**: Build the **router** as a single FastAPI endpoint that:

    - Takes a task prompt

    - Calls local Ollama with confidence scoring

    - Falls back to Kaggle/Modal if confidence <0.7

3. **Weekend**: 

    - Deploy Ollama on one Intel MBP via Docker. Benchmark latency vs M1 Pro.

**Skip self-learning until you have 100+ real user tasks logged and a <85% success rate to optimize.**

This approach gets you to **$0 cost for most inference** within a week, with a clear path to specialization without research-level complexity.

