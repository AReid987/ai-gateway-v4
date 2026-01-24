---
type: Page
title: 'AI Gateway v4: How to, Features, & Set-Up'
description: null
icon: null
createdAt: '2025-11-30T07:08:08.540Z'
creationDate: 2025-11-30 01:08
modificationDate: 2025-11-30 01:09
tags: []
coverImage: null
---

### **How It Works**

**Litellm Proxy Server** acts as a persistent LLM gateway. 

[LiteLLM - Getting Started | liteLLM](https://docs.litellm.ai/docs/)

- You configure all your providers, models, load balancing, fallback, and retry logic in a single config file 

    (usually YAML or JSON) 

- You can run this proxy **locally on your macOS machine** or **deploy it to a remote server** 

    (VPS, cloud, Docker, etc.) 

    [LiteLLM Proxy for High-Availability LLM Services: Load Balancing Techniques](https://www.tanyongsheng.com/note/litellm-proxy-for-high-availability-llm-services-load-balancing-techniques/)

- Once running, you simply point your Claude code/Claude-flow

    (or any other client) 

- to the Litellm proxy endpoint 

    (e.g., `http://localhost:4000` or your remote server’s address).

#### **No need to reconfigure or restart Litellm for each project**

- all your projects can use the same endpoint and benefit from your 

    - centralized config, 

    - quotas, 

    - and caching 

[LiteLLM - Getting Started | liteLLM](https://docs.litellm.ai/docs/)

.

---

## **Key Features for Your Use Case**

#### **Centralized API key management:** 

- Store all your keys in one config file or environment, not scattered across projects 

    [Untitled](https://www.datacamp.com/tutorial/litellm)

#### **Provider/model routing, fallback, and retries:** 

- Define your logic once; Litellm handles it for every request 

    [Router - Load Balancing | liteLLM](https://docs.litellm.ai/docs/routing)

#### **Load balancing and quota tracking:** 

- Litellm distributes requests and tracks usage across all configured providers/models 

    [LiteLLM Proxy for High-Availability LLM Services: Load Balancing Techniques](https://www.tanyongsheng.com/note/litellm-proxy-for-high-availability-llm-services-load-balancing-techniques/)

.

#### **Caching:** 

- Enable caching in Litellm to maximize quota efficiency for all clients 

    [LiteLLM Proxy for High-Availability LLM Services: Load Balancing Techniques](https://www.tanyongsheng.com/note/litellm-proxy-for-high-availability-llm-services-load-balancing-techniques/)

#### **Environment support:** 

- You can specify which models/providers are available in which environments 

    (development, production, etc.) 

    [Overview | liteLLM](https://docs.litellm.ai/docs/proxy/configs)

---

## **Typical Setup Workflow**

### **Write your Litellm config** 

(YAML/JSON) with all providers, models, keys, and routing logic.

### **Start the Litellm proxy server** 

(locally or remotely).

### **Point all your projects/clients**

(Claude code, Claude-flow, etc.) to the Litellm proxy endpoint.

### **Use as normal**

no need to reconfigure or restart for each project.

---

### **Example: Centralized Litellm Setup**

Suppose you have this config (`litellm-config.yaml`):

```yaml
model_list:
  - model_name: gpt-4o
    litellm_params:
      model: openai/gpt-4o
      api_key: sk-...
  - model_name: claude-3-sonnet
    litellm_params:
      model: anthropic/claude-3-sonnet
      api_key: sk-...
  - model_name: mistral-large
    litellm_params:
      model: mistral/mistral-large
      api_key: sk-...
  # ...add more as needed
router:
  fallback: true
  retry: 3
  load_balancer: round_robin
cache:
  enabled: true
  backend: redis
  ttl: 3600
```

### Start Litellm with:

```bash
litellm --config litellm-config.yaml
```

Now, **all your projects** can use `http://localhost:4000` 

(or your remote server) as their LLM endpoint, 

and Litellm will handle everything else 

[LiteLLM - Getting Started | liteLLM](https://docs.litellm.ai/docs/)

[LiteLLM Proxy for High-Availability LLM Services: Load Balancing Techniques](https://www.tanyongsheng.com/note/litellm-proxy-for-high-availability-llm-services-load-balancing-techniques/)

.

---

## **Remote Access**

- If you run Litellm on a remote server, just use the server’s public IP or DNS as the endpoint.

- Secure with authentication or firewall rules as needed.

---

### **Conclusion**

**You only need to set up and configure Litellm once.** After that, you can use it as a persistent, centralized LLM gateway for all your projects, both locally and remotely, with all your API keys, models, and logic managed in one place 

[LiteLLM - Getting Started | liteLLM](https://docs.litellm.ai/docs/)

[LiteLLM Proxy for High-Availability LLM Services: Load Balancing Techniques](https://www.tanyongsheng.com/note/litellm-proxy-for-high-availability-llm-services-load-balancing-techniques/)

[Untitled](https://www.datacamp.com/tutorial/litellm)

*. This is a core design feature of Litellm and is widely used for exactly this purpose.*

---
