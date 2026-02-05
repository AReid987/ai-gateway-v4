# AI Gateway

The **AI Gateway** is the central processing unit of the platform, built with Python and LiteLLM. It orchestrates interactions between clients and various LLM providers, ensuring reliability, observability, and context awareness.

## Architecture

![Gateway Architecture](../../docs/assets/gateway-arch.png)

## Configuration

Configuration is managed via `config.yaml` and environment variables.

### Key Environment Variables (`.env`)
- `OPENAI_API_KEY`: For OpenAI models.
- `ANTHROPIC_API_KEY`: For Claude models.
- `GEMINI_API_KEY`: For Google Gemini models.
- `DATABASE_URL`: Connection string for PostgreSQL (if used).
- `REDIS_URL`: Connection string for Redis cache.

### Docker Composition

The `docker-compose.yml` orchestrates the following services:

| Service | Port | Description |
| :--- | :--- | :--- |
| `litellm` | `4000` | Core Gateway Service |
| `redis` | `6379` | Response Caching |
| `chromadb` | `8000` | Vector Store for Brain |
| `prometheus` | `9090` | Metrics Collection |
| `grafana` | `3000` | Visualization Dashboard |
| `nginx` | `80` | Reverse Proxy / Load Balancer |

## Running Locally

### With PDM (Recommended for Dev)
1.  **Install**: `pdm install`
2.  **Run**: `pdm run start`

### With Docker
1.  **Build & Run**: `docker compose up -d`
