---
type: Page
title: 'AI Gateway v4: System Design'
description: null
icon: null
createdAt: '2025-12-19T19:35:59.737Z'
creationDate: 2025-12-19 13:35
modificationDate: 2025-12-19 20:42
tags: []
coverImage: null
---

I want to make an AI Gateway that will enable sending requests to a single FastAPI Endpoint in order to route requests between any number of LLM Inference prediction provider endpoint. my own fastapi endpoint would receive a request for example while using my claude code hive-mind instance and the first step of the ai gateway would be for an intelligent router to select the most appropriate model for the given step of that current task. i want to combine, copy / recreate or integrate as applicable / possible feature from Not Diamond, LiteLLM, Helicone, and Portkey
​
​I need observability, intelligent routing to any number of (infinite) LLM Inference providers, automatic fallbacks, retries, caching, load balancing, prompt management, evaluations, and the ability to integrate with claude code hive mind, langchain, langgraph, autogen (AG2)

## Not Diamond OSS

[GitHub - Not-Diamond/RoRF: Routing on Random Forest (RoRF)](https://github.com/Not-Diamond/RoRF/)

[What is Not Diamond?](https://docs.notdiamond.ai/docs/what-is-not-diamond)

## LiteLLM

[LiteLLM](https://www.litellm.ai/)

## Portkey

[Enterprise-grade AI Gateway | Portkey](https://portkey.ai/features/ai-gateway)

[Full-stack observability for AI apps| Portkey](https://portkey.ai/features/observability)

[GitHub - Portkey-AI/gateway: A blazing fast AI Gateway with integrated guardrails. Route to 200+ LLMs, 50+ AI Guardrails with 1 fast & friendly API.](https://github.com/Portkey-AI/gateway)

[What is Portkey? - Portkey Docs](https://portkey.ai/docs/introduction/what-is-portkey)

## Helicone

[LiteLLM Integration - Helicone OSS LLM Observability](https://docs.helicone.ai/gateway/integrations/litellm)

[LangGraph Integration - Helicone OSS LLM Observability](https://docs.helicone.ai/gateway/integrations/langgraph)

[Claude Agent SDK Integration - Helicone OSS LLM Observability](https://docs.helicone.ai/gateway/integrations/claude-agent-sdk)

[DSPy - Helicone OSS LLM Observability](https://docs.helicone.ai/gateway/integrations/dpsy)

[Open Source - Helicone OSS LLM Observability](https://docs.helicone.ai/references/open-source)

[Helicone Guides - Helicone OSS LLM Observability](https://docs.helicone.ai/guides/overview)

[Quickstart - Helicone OSS LLM Observability](https://docs.helicone.ai/getting-started/quick-start)

