# Unnamed CodeViz Diagram

```mermaid
graph TD

    base.cv::user["**Developer / AI Agent**<br>[External]"]
    base.cv::google_gemini["**Google Gemini**<br>config.yaml `model: gemini/gemini-1.5-pro-latest`"]
    base.cv::openai["**OpenAI**<br>01-ai-gateway-requirments-gathering/Pages/AI Gateway v4 How to, Features, & Set-Up.md `model: openai/gpt-4o`, 01-ai-gateway-requirments-gathering/Pages/Infinite Router & Auto Claude.md `model: openai/z-ai/glm-4.6`"]
    base.cv::anthropic["**Anthropic**<br>01-ai-gateway-requirments-gathering/Pages/Meta Gateway.md `self.strong_models = ["anthropic/claude-3-5-sonnet-20240620"]`"]
    base.cv::openrouter["**OpenRouter**<br>config.yaml `model: openrouter/google/gemini-2.0-flash-exp:free`"]
    base.cv::mistral_ai["**Mistral AI**<br>config.yaml `model: openrouter/mistralai/mistral-large-2407`"]
    base.cv::groq["**Groq**<br>config.yaml `model: groq/llama3-70b-8192`"]
    base.cv::cerebras["**Cerebras**<br>config.yaml `CEREBRAS_API_KEY=${CEREBRAS_API_KEY}`"]
    base.cv::cloudflare_ai["**Cloudflare Workers AI**<br>config.yaml `model: cloudflare/@cf/meta/llama-3-8b-instruct`"]
    base.cv::github_models["**GitHub Models API**<br>config.yaml `model: github/gpt-4o`"]
    base.cv::moonshot["**Moonshot AI (Kimi)**<br>config.yaml `model: openai/moonshot-v1-8k`"]
    base.cv::z_ai["**Z.ai**<br>config.yaml `model: openai/glm-4.7`"]
    base.cv::ollama["**Ollama**<br>00-ai-gateway-system-design-ideation/AI Gateway - Universal Socket Adapter.md `local Llama 3 via Ollama`"]
    base.cv::helicone["**Helicone**<br>config.yaml `callbacks: - helicone`"]
    base.cv::portkey["**Portkey**<br>02-ai-gateway-context-engineering/00-ai-gateway-project-brief.md `Helicone/Portkey integration`"]
    base.cv::slack["**Slack**<br>config.yaml `alerting: - slack`"]
    subgraph base.cv::ai_gateway["**AI Gateway v4**<br>[External]"]
        base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"]
        base.cv::nginx["**Nginx Proxy**<br>apps/gateway/docker-compose.yml `nginx:`, packages/infrastructure/nginx/nginx.conf `server {`"]
        base.cv::redis["**Redis Cache**<br>apps/gateway/docker-compose.yml `redis:`"]
        base.cv::chromadb["**ChromaDB Vector Database**<br>apps/gateway/docker-compose.yml `chromadb:`, packages/brain/src/brain/episodic.py `ChromaDBMemory`"]
        base.cv::prometheus["**Prometheus Metrics**<br>apps/gateway/docker-compose.yml `prometheus:`, apps/gateway/config/prometheus.yml `scrape_configs`"]
        base.cv::grafana["**Grafana Dashboards**<br>apps/gateway/docker-compose.yml `grafana:`, apps/gateway/config/grafana/datasources/datasource.yml `datasources:`"]
        base.cv::tui_console["**TUI Console**<br>apps/tui-console/pyproject.toml `name = "tui-console"`, apps/tui-console/src/app.py `class TuiApp(App):`"]
        base.cv::web_dashboard["**Web Dashboard**<br>apps/web-dashboard/package.json `"name": "web-dashboard"`, apps/web-dashboard/app/page.tsx `export default function Home() {`"]
        %% Edges at this level (grouped by source)
        base.cv::tui_console["**TUI Console**<br>apps/tui-console/pyproject.toml `name = "tui-console"`, apps/tui-console/src/app.py `class TuiApp(App):`"] -->|"Makes API requests to"| base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"]
        base.cv::web_dashboard["**Web Dashboard**<br>apps/web-dashboard/package.json `"name": "web-dashboard"`, apps/web-dashboard/app/page.tsx `export default function Home() {`"] -->|"Queries metrics from"| base.cv::grafana["**Grafana Dashboards**<br>apps/gateway/docker-compose.yml `grafana:`, apps/gateway/config/grafana/datasources/datasource.yml `datasources:`"]
        base.cv::nginx["**Nginx Proxy**<br>apps/gateway/docker-compose.yml `nginx:`, packages/infrastructure/nginx/nginx.conf `server {`"] -->|"Forwards requests to"| base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"]
        base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Uses as cache and rate limiter"| base.cv::redis["**Redis Cache**<br>apps/gateway/docker-compose.yml `redis:`"]
        base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Stores episodic memory in"| base.cv::chromadb["**ChromaDB Vector Database**<br>apps/gateway/docker-compose.yml `chromadb:`, packages/brain/src/brain/episodic.py `ChromaDBMemory`"]
        base.cv::prometheus["**Prometheus Metrics**<br>apps/gateway/docker-compose.yml `prometheus:`, apps/gateway/config/prometheus.yml `scrape_configs`"] -->|"Scrapes metrics from"| base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"]
        base.cv::grafana["**Grafana Dashboards**<br>apps/gateway/docker-compose.yml `grafana:`, apps/gateway/config/grafana/datasources/datasource.yml `datasources:`"] -->|"Queries data from"| base.cv::prometheus["**Prometheus Metrics**<br>apps/gateway/docker-compose.yml `prometheus:`, apps/gateway/config/prometheus.yml `scrape_configs`"]
    end
    %% Edges at this level (grouped by source)
    base.cv::user["**Developer / AI Agent**<br>[External]"] -->|"Uses"| base.cv::tui_console["**TUI Console**<br>apps/tui-console/pyproject.toml `name = "tui-console"`, apps/tui-console/src/app.py `class TuiApp(App):`"]
    base.cv::user["**Developer / AI Agent**<br>[External]"] -->|"Uses"| base.cv::web_dashboard["**Web Dashboard**<br>apps/web-dashboard/package.json `"name": "web-dashboard"`, apps/web-dashboard/app/page.tsx `export default function Home() {`"]
    base.cv::user["**Developer / AI Agent**<br>[External]"] -->|"Makes API requests to"| base.cv::ai_gateway["**AI Gateway v4**<br>[External]"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::google_gemini["**Google Gemini**<br>config.yaml `model: gemini/gemini-1.5-pro-latest`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::openai["**OpenAI**<br>01-ai-gateway-requirments-gathering/Pages/AI Gateway v4 How to, Features, & Set-Up.md `model: openai/gpt-4o`, 01-ai-gateway-requirments-gathering/Pages/Infinite Router & Auto Claude.md `model: openai/z-ai/glm-4.6`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::anthropic["**Anthropic**<br>01-ai-gateway-requirments-gathering/Pages/Meta Gateway.md `self.strong_models = ["anthropic/claude-3-5-sonnet-20240620"]`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::openrouter["**OpenRouter**<br>config.yaml `model: openrouter/google/gemini-2.0-flash-exp:free`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::mistral_ai["**Mistral AI**<br>config.yaml `model: openrouter/mistralai/mistral-large-2407`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::groq["**Groq**<br>config.yaml `model: groq/llama3-70b-8192`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::cerebras["**Cerebras**<br>config.yaml `CEREBRAS_API_KEY=${CEREBRAS_API_KEY}`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::cloudflare_ai["**Cloudflare Workers AI**<br>config.yaml `model: cloudflare/@cf/meta/llama-3-8b-instruct`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::github_models["**GitHub Models API**<br>config.yaml `model: github/gpt-4o`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::moonshot["**Moonshot AI (Kimi)**<br>config.yaml `model: openai/moonshot-v1-8k`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::z_ai["**Z.ai**<br>config.yaml `model: openai/glm-4.7`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Routes requests to"| base.cv::ollama["**Ollama**<br>00-ai-gateway-system-design-ideation/AI Gateway - Universal Socket Adapter.md `local Llama 3 via Ollama`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Sends logs/callbacks to"| base.cv::helicone["**Helicone**<br>config.yaml `callbacks: - helicone`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Sends logs/callbacks to"| base.cv::portkey["**Portkey**<br>02-ai-gateway-context-engineering/00-ai-gateway-project-brief.md `Helicone/Portkey integration`"]
    base.cv::litellm["**LiteLLM AI Gateway Engine**<br>apps/gateway/docker-compose.yml `litellm:`, apps/gateway/src/main.py `start_litellm_proxy`"] -->|"Sends alerts to"| base.cv::slack["**Slack**<br>config.yaml `alerting: - slack`"]

```
---
*Generated by [CodeViz.ai](https://codeviz.ai) on 2/2/2026, 8:40:41 PM*
