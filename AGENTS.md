# AI Gateway v4 - Agent Guide

This document provides essential information for AI coding agents working on the AI Gateway v4 project.

## Project Overview

AI Gateway v4 is a robust, high-performance platform for managing, routing, and observing LLM interactions. It serves as a unified interface between client applications and multiple LLM providers (OpenAI, Anthropic, Google Gemini, Local LLMs via Ollama/Exo).

### Key Capabilities

- **Intelligent Routing**: Routes requests to optimal LLM providers based on quota, availability, and cost
- **Multi-Provider Support**: Integrates with Gemini, Kimi, Z.ai, Groq, OpenRouter, HuggingFace, GitHub, Cloudflare
- **Episodic Memory**: Vector-based memory system using ChromaDB for context retention
- **Quota Management**: Redis-based sliding window rate limiting for API quotas
- **Observability**: Prometheus metrics and Grafana dashboards
- **Load Balancing**: Usage-based routing with fallback strategies

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Monorepo** | PNPM Workspaces + Turbo |
| **Gateway Core** | Python 3.12+, FastAPI, LiteLLM, PDM |
| **TUI Console** | Python 3.12+, Textual |
| **Web Dashboard** | Next.js 14, React 18, TypeScript, Tailwind CSS |
| **Memory** | ChromaDB (vector store) |
| **Cache** | Redis |
| **Observability** | Prometheus, Grafana |
| **Proxy** | Nginx |

## Project Structure

```
├── apps/
│   ├── gateway/           # Core Python API service (FastAPI + LiteLLM)
│   │   ├── src/
│   │   │   ├── main.py           # FastAPI entry point
│   │   │   ├── orchestrator.py   # Task decomposition & delegation logic
│   │   │   ├── messaging.py      # Redis pub/sub messaging
│   │   │   ├── quota.py          # Quota managers (Zai, Kimi)
│   │   │   └── config_generator.py
│   │   ├── docker-compose.yml    # Full stack Docker setup
│   │   ├── pyproject.toml        # PDM Python dependencies
│   │   └── config/
│   │       ├── prometheus.yml
│   │       └── grafana/
│   ├── tui-console/       # Terminal UI application
│   │   ├── src/app.py     # Textual-based TUI
│   │   └── pyproject.toml
│   └── web-dashboard/     # Next.js admin interface
│       ├── app/page.tsx
│       └── package.json
├── packages/
│   ├── brain/             # Shared memory/context package
│   │   └── src/brain/
│   │       └── episodic.py     # EpisodicMemory class (ChromaDB)
│   └── infrastructure/    # Deployment configs
│       └── nginx/nginx.conf
├── config.yaml            # LiteLLM model configuration
├── turbo.json             # Turbo task orchestration
└── pnpm-workspace.yaml    # Workspace definition
```

## Build and Development Commands

### Prerequisites

- Node.js >= 24
- PNPM >= 10.28.2
- Python 3.12+
- PDM (Python Dependency Manager)

### Installation

```bash
# Install all dependencies (Node + Python)
pnpm install
```

### Development

```bash
# Start all services (except TUI)
pnpm dev
# OR
turbo run dev

# Start gateway only
cd apps/gateway && pdm run start
# OR
pnpm --filter @ai-gateway-v4/gateway dev

# Start TUI console
pnpm tui
# OR
cd apps/tui-console && pdm run dev

# Start web dashboard
cd apps/web-dashboard && pnpm dev  # http://localhost:3000
```

### Docker Deployment

```bash
cd apps/gateway
docker compose up -d
```

Services started:
- LiteLLM Gateway: http://localhost:4000
- Redis: localhost:6379
- ChromaDB: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- Nginx: http://localhost:80

### Build

```bash
# Build all packages
turbo run build

# Build specific package
turbo run build --filter @ai-gateway-v4/gateway
```

### Linting and Formatting

```bash
# Run all linting
turbo run lint

# Format all code
pnpm format
# Uses Prettier for: ts, tsx, md, json, py
```

## Architecture Details

### Gateway Service (apps/gateway)

The core service implements a hierarchical agent architecture:

1. **Orchestrator** (`orchestrator.py`)
   - Receives tasks via `/v1/orchestrate` endpoint
   - Selects "Architect" model using load balancing (Round-Robin/Random)
   - Decomposes complex tasks into subtasks
   - Delegates subtasks to "Worker" models
   - Aggregates results and returns final response

2. **Architect Model Pool** (Tier 1)
   - `hive-architect-kimi`: Moonshot Kimi (quota: 200 req/2h)
   - `hive-architect-zai`: Z.ai GLM-4.7 (quota: 120 req/5h)
   - `hive-architect`: Gemini Pro (high quota fallback)

3. **Worker Model Pool** (Tier 2/3)
   - `hive-worker`: OpenRouter models (Gemini Flash, Mistral)
   - `hive-worker-tier3`: Cost-effective options (HuggingFace, GitHub, Cloudflare, Groq)
   - `hive-slm`: Local Exo cluster for subtask execution

4. **Quota Management** (`quota.py`)
   - Redis-backed sliding window rate limiting
   - `ZaiQuotaManager`: 120 requests per 5-hour window
   - `KimiQuotaManager`: 200 requests per 2-hour window
   - Uses Redis sorted sets for O(log N) window operations

5. **Messaging** (`messaging.py`)
   - `AsyncMessenger`: Async Redis pub/sub for event streaming
   - Publishes completion events on `agent.events` channel

6. **Memory Integration**
   - Uses `brain` package for episodic memory
   - Retrieves "Golden Rules" before task decomposition
   - Stores task context for future reference

### Brain Package (packages/brain)

Shared memory layer using ChromaDB:

```python
from brain.episodic import EpisodicMemory

memory = EpisodicMemory()
memory.add_memory("Important learning", {"tag": "golden_rule"})
memories = memory.recall("query text", n_results=5)
golden_rules = memory.get_golden_rules()
```

- Connects to ChromaDB at `CHROMA_HOST:CHROMA_PORT` (default: localhost:8000)
- Collection name: `episodic_memory`
- Supports metadata tagging for priority retrieval

### TUI Console (apps/tui-console)

Textual-based terminal interface:
- Real-time gateway health monitoring
- Streaming chat interface
- Keyboard shortcuts: Ctrl+Q (quit), Ctrl+S (toggle scroll), Ctrl+C (clear log)
- Connects to gateway at `GATEWAY_URL` (default: http://localhost:4000)

## Configuration

### Environment Variables

Copy `apps/gateway/.env.example` to `.env` and configure:

| Variable | Purpose |
|----------|---------|
| `GEMINI_API_KEY` | Google Gemini API access |
| `GROQ_API_KEY` | Groq API access |
| `OPENROUTER_API_KEY` | OpenRouter API access |
| `ZAI_API_KEY` | Z.ai API access |
| `KIMI_API_KEY` | Moonshot Kimi API access |
| `HUGGINGFACE_API_KEY` | HuggingFace inference |
| `GITHUB_TOK_API_KEY` | GitHub Models API |
| `CLOUDFLARE_API_KEY` | Cloudflare Workers AI |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account |
| `LITELLM_MASTER_KEY` | LiteLLM admin key |
| `REDIS_HOST` | Redis hostname (default: redis) |
| `REDIS_PORT` | Redis port (default: 6379) |
| `CHROMA_HOST` | ChromaDB hostname (default: localhost) |
| `CHROMA_PORT` | ChromaDB port (default: 8000) |

### Model Configuration (config.yaml)

Defines model aliases and routing rules for LiteLLM:
- Model groups with load balancing
- Rate limits (RPM/TPM)
- Timeout configurations
- Redis-based caching

## Testing Strategy

```bash
# Run gateway tests
cd apps/gateway && pdm run test
# OR
turbo run @ai-gateway-v4/gateway#test

# Run all tests
turbo run test
```

**Note**: Currently minimal test coverage. New features should include:
- Unit tests for quota managers
- Integration tests for orchestrator
- API endpoint tests using FastAPI TestClient

## Code Style Guidelines

### Python
- **Formatter**: Black (run via `pdm run black .`)
- **Type Hints**: Use typing module for function signatures
- **Async**: Prefer `asyncio` and `async`/`await` for I/O operations
- **Imports**: Group as: stdlib, third-party, local

### TypeScript/JavaScript
- **Formatter**: Prettier
- **Framework**: Next.js with App Router pattern
- **Styling**: Tailwind CSS

### General
- Use descriptive variable names
- Include docstrings for classes and public methods
- Add type hints where possible
- Keep functions focused and modular

## Security Considerations

- **API Keys**: Never commit `.env` files. Use environment variables only.
- **Master Key**: `LITELLM_MASTER_KEY` controls admin access to LiteLLM proxy
- **CORS**: Gateway currently allows all origins in development
- **Rate Limiting**: Implemented at quota manager level; consider adding per-user limits
- **SSL**: Nginx config has placeholder for SSL (port 443)

## Common Development Tasks

### Adding a New Model Provider

1. Add model configuration to `config.yaml`
2. Add API key environment variable to `.env.example`
3. If quota-managed, create new quota manager in `quota.py`
4. Update orchestrator model selection logic
5. Test via TUI or API

### Modifying the Orchestrator

1. Edit `apps/gateway/src/orchestrator.py`
2. Test with: `curl -X POST http://localhost:4000/v1/orchestrate -H "Content-Type: application/json" -d '{"task": "test"}'`
3. Monitor logs for model selection and task decomposition

### Working with Memory

1. Ensure ChromaDB is running: `docker compose up -d chromadb`
2. Use `EpisodicMemory` class from `brain` package
3. Tag important memories with `{"tag": "golden_rule"}` for priority retrieval

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Gateway won't start | Check Redis is running; verify `.env` variables |
| Quota errors | Check Redis connection; verify API key quotas |
| ChromaDB connection failed | Ensure `CHROMA_HOST` matches Docker network |
| TUI shows "Gateway unreachable" | Verify gateway running on port 4000 |
| Model routing fails | Check `config.yaml` syntax; verify API keys |

## Documentation

Additional documentation is in `/docs`:
- System design documents
- Requirements gathering
- UI mockups
- Worker node setup guide
- TUI architecture notes

## License

MIT
