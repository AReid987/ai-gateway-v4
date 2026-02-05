# AI Gateway v4 Monorepo

Welcome to the **AI Gateway v4**, a robust, high-performance platform for managing, routing, and observing LLM interactions.

## System Context (C4)

```mermaid
C4Context
    title System Context Diagram for AI Gateway v4

    Person(user, "User", "Developer or Application consuming LLM APIs")
    System(gateway_system, "AI Gateway System", "Routes requests, manages quotas, and provides memory")

    System_Ext(openai, "OpenAI", "LLM Provider")
    System_Ext(anthropic, "Anthropic", "LLM Provider")
    System_Ext(google, "Google Gemini", "LLM Provider")
    System_Ext(local_llm, "Local LLMs", "Ollama / Exo")

    Rel(user, gateway_system, "Sends Prompts / Configures")
    Rel(gateway_system, openai, "Forwards Requests", "HTTPS/JSON")
    Rel(gateway_system, anthropic, "Forwards Requests", "HTTPS/JSON")
    Rel(gateway_system, google, "Forwards Requests", "HTTPS/JSON")
    Rel(gateway_system, local_llm, "Forwards Requests", "HTTPS/JSON")
```

## Roadmap

- [x] **Monorepo Structure**: Turbo + PNPM + PDM setup.
- [x] **Core Gateway**: Python service with LiteLLM integration.
- [x] **Observability**: Logging and basic metrics.
- [x] **Episodic Memory**: `brain` package with ChromaDB vector store.
- [x] **TUI Console**: Textual-based terminal interface.
- [/] **Web Dashboard**: Next.js admin UI (in progress).
- [ ] **Advanced Auth**: User management and RBAC.
- [ ] **Billing**: Usage tracking and cost calculation.
- [ ] **Plugins**: Extensible middleware system.

## Project Structure

- **`/apps`**
    - `gateway`: Core Python API service.
    - `tui-console`: Terminal UI for monitoring.
    - `web-dashboard`: Next.js web interface.
- **`/packages`**
    - `brain`: Memory and context logic.
    - `infrastructure`: Configs (Nginx, Docker).

## Quickstart

### Option A: Local Development (Monorepo)

Best for active development of the codebase.

**Prerequisites**: Node.js 20+, PNPM 9+, Python 3.12+, PDM.

1.  **Install Dependencies**
    ```bash
    pnpm install
    # Python dependencies will typically be installed automatically when running dev
    # or you can run `pdm install` in specific app directories.
    ```

2.  **Start Services**
    ```bash
    turbo run dev
    ```
    - API Gateway: `http://localhost:4000`
    - Web Dashboard: `http://localhost:3000`
    - TUI: Launches in terminal (if run separately)

### Option B: Docker Compose

Best for running the backend stack (Gateway + Redis + Chroma + Prometheus).

1.  **Navigate to Gateway App**
    ```bash
    cd apps/gateway
    ```

2.  **Start Containers**
    ```bash
    docker compose up -d
    ```
    This spins up:
    - **LiteLLM Gateway**: 4000
    - **Redis**: 6379
    - **ChromaDB**: 8000
    - **Prometheus**: 9090
    - **Grafana**: 3000
    - **Nginx**: 80

## License

MIT
