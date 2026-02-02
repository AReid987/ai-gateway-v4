---
type: Page
title: Worker Node Setup
description: How to configure Edge Workers (Ollama + Tailscale) for the AI Gateway
createdAt: '2026-01-28T12:00:00.000Z'
tags: [infrastructure, worker, ollama]
---

# Worker Node Setup Guide

This guide describes how to turn a secondary device (e.g., an old Intel MacBook or a Linux server) into a "Hired Gun" worker node for the Omni-Flow system.

## Prerequisites

- **Hardware**: Any machine capable of running Ollama (8GB+ RAM recommended).
- **Network**: Tailscale installed on both the Gateway (Coordinator) and the Worker.
- **Software**: Ollama.

## 1. Install & Configure Ollama

On the Worker Node:

1.  **Install Ollama**:
    ```bash
    curl -fsSL https://ollama.com/install.sh | sh
    ```

2.  **Pull Required Models**:
    Pre-load the models you intend to use (e.g., Llama 3 for general tasks).
    ```bash
    ollama run llama3
    ```

3.  **Expose Ollama to Network**:
    By default, Ollama only listens on `127.0.0.1`. You need to bind it to `0.0.0.0` or your Tailscale IP.

    *Linux (Systemd):*
    Edit the service file:
    ```bash
    sudo systemctl edit ollama.service
    ```
    Add/Modify:
    ```ini
    [Service]
    Environment="OLLAMA_HOST=0.0.0.0"
    ```
    Restart:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart ollama
    ```

    *Mac:*
    Set `OLLAMA_HOST=0.0.0.0` in your environment or launch script.

## 2. Connect via Tailscale

1.  **Install Tailscale**:
    Follow instructions at [tailscale.com](https://tailscale.com).

2.  **Get Worker IP**:
    Run `tailscale ip` on the worker machine.
    Example: `100.x.y.z`

3.  **Verify Connection from Gateway**:
    From your primary machine (the Gateway):
    ```bash
    curl http://100.x.y.z:11434/api/tags
    ```
    You should see a JSON list of models.

## 3. Register with Gateway

Add the worker to your `litellm` configuration or `orchestrator.py` logic.

**Example `orchestrator.py` update (conceptual):**

```python
# In UniversalModelClient or similar adapter
client = UniversalModelClient(
    base_url="http://100.x.y.z:11434",
    default_model="ollama/llama3"
)
```

## Troubleshooting

- **Connection Refused**: Ensure `OLLAMA_HOST` is set correctly on the worker.
- **Slow Performance**: Check network latency over Tailscale (`ping 100.x.y.z`).
- **Model Not Found**: Ensure you ran `ollama pull <model>` on the **worker**, not just the gateway.
