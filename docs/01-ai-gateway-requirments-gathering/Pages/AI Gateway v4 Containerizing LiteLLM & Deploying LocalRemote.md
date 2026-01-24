---
type: Page
title: 'AI Gateway v4: Containerizing LiteLLM & Deploying Local/Remote'
description: null
icon: null
createdAt: '2025-11-30T07:05:50.009Z'
creationDate: 2025-11-30 01:05
modificationDate: 2025-11-30 01:10
tags: []
coverImage: null
---

# **Containerizing Litellm**

Litellm is designed to run as a persistent service, and it can be easily containerized with Docker. You would:

## **Create a Dockerfile** 

for Litellm (or use an official/community image if available).

## **Mount your config file** 

(with all API keys, models, routing, etc.) into the container.

## **Expose the Litellm port** 

(default is 4000) so your local and remote projects can access it.

---

## **Deploying on a Free Tier Server**

### **Cloud Providers:** 

- Free tiers from Oracle Cloud, Google Cloud, AWS (t2.micro/t3.micro), Render, Railway, and others can run Docker containers for free or very low cost 

    [Free Docker Hosting: Top 7 Services for Developers in 2025 | 1Byte](https://blog.1byte.com/free-docker-hosting/)

    [Untitled](https://medium.com/codex/run-your-docker-containers-for-free-in-the-cloud-and-for-unlimited-time-361515cb0876)

    [Untitled](https://www.reddit.com/r/docker/comments/c3urip/what_is_a_cheap_or_even_free_way_of_hosting_a/)

### **Resource Limits:** 

- Free tiers typically offer 1 vCPU and 0.5–1 GB RAM, 

    which is enough for a single-user Litellm proxy 

    unless you have extremely high concurrency or very large models 

    [Free Docker Hosting: Top 7 Services for Developers in 2025 | 1Byte](https://blog.1byte.com/free-docker-hosting/)

    [Untitled](https://www.reddit.com/r/docker/comments/c3urip/what_is_a_cheap_or_even_free_way_of_hosting_a/)

### **Usage Quotas:** 

- The main quota bottleneck will be your LLM API quotas, not the server itself. 

- As long as your server is up and reachable, Litellm will handle routing and quota management for your API keys.

