import requests
import yaml
import os

def fetch_openrouter_free_models():
    """Fetches and sorts free models from OpenRouter."""
    try:
        response = requests.get("https://openrouter.ai/api/v1/models")
        if response.status_code != 200:
            print("Warning: Failed to fetch OpenRouter models.")
            return []

        all_models = response.json().get("data", [])
        free_models = []

        for m in all_models:
            pricing = m.get("pricing", {})
            prompt_price = float(pricing.get("prompt", 0))
            completion_price = float(pricing.get("completion", 0))

            # Strict "Free" check
            if prompt_price == 0 and completion_price == 0:
                if "deprecated" not in m.get("id", ""):
                     free_models.append(m)

        free_models.sort(key=lambda x: x.get("context_length", 0), reverse=True)
        return free_models
    except Exception as e:
        print(f"Error fetching OpenRouter models: {e}")
        return []

def generate_config():
    """Generates the litellm_config.yaml dynamically."""

    free_or_models = fetch_openrouter_free_models()

    best_free_or_id = "openrouter/google/gemini-2.0-flash-exp:free"
    second_best_or_id = "openrouter/mistralai/mistral-7b-instruct:free"

    if free_or_models:
        best_free_or_id = f"openrouter/{free_or_models[0]['id']}"
        print(f"Selected Best Free OpenRouter Model: {best_free_or_id}")
        if len(free_or_models) > 1:
             second_best_or_id = f"openrouter/{free_or_models[1]['id']}"

    config = {
        "model_list": [
            # =================================================================
            # TIER 1: HIVE ARCHITECT (High Intelligence)
            # Strategy: Load Balanced (Z.ai, Kimi, Gemini)
            # =================================================================
            {
                "model_name": "hive-architect", # Gemini 1.5 Pro
                "litellm_params": {
                    "model": "gemini/gemini-1.5-pro-latest",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "rpm": 2,
                    "tpm": 32000,
                    "timeout": 120
                }
            },
            {
                "model_name": "hive-architect-kimi", # Kimi K2.5
                "litellm_params": {
                    "model": "openai/moonshot-v1-8k",
                    "api_base": "https://api.moonshot.ai/v1",
                    "api_key": "os.environ/KIMI_API_KEY"
                }
            },
            {
                "model_name": "hive-architect-zai", # Z.ai GLM-4.7
                "litellm_params": {
                    "model": "openai/glm-4.7",
                    "api_base": "https://api.z.ai/api/paas/v4/chat/completions",
                    "api_key": "os.environ/ZAI_API_KEY"
                }
            },

            # =================================================================
            # TIER 2: HIVE WORKER (Reliable & Cost Effective)
            # Strategy: OpenRouter Best Free & Mistral
            # =================================================================
            {
                "model_name": "hive-worker",
                "litellm_params": {
                    "model": best_free_or_id,
                    "api_key": "os.environ/OPENROUTER_API_KEY"
                }
            },
            {
                "model_name": "hive-worker",
                "litellm_params": {
                    "model": "openrouter/mistralai/mistral-large-2407", # Example Mistral Large via OR
                    "api_key": "os.environ/OPENROUTER_API_KEY"
                }
            },
             {
                "model_name": "hive-worker",
                "litellm_params": {
                     "model": second_best_or_id,
                     "api_key": "os.environ/OPENROUTER_API_KEY"
                }
            },

            # =================================================================
            # TIER 3: GENERAL WORKER (Fallback / Specific Providers)
            # Strategy: Huggingface, Github, Cloudflare, Groq, Flash
            # =================================================================
            {
                "model_name": "hive-worker-tier3",
                "litellm_params": {
                    "model": "huggingface/meta-llama/Meta-Llama-3-8B-Instruct",
                    "api_key": "os.environ/HUGGINGFACE_API_KEY"
                }
            },
            {
                "model_name": "hive-worker-tier3",
                "litellm_params": {
                    "model": "github/gpt-4o",
                    "api_key": "os.environ/GITHUB_TOK_API_KEY"
                }
            },
            {
                "model_name": "hive-worker-tier3",
                "litellm_params": {
                    "model": "cloudflare/@cf/meta/llama-3-8b-instruct",
                    "api_base": "https://api.cloudflare.com/client/v4/accounts/{os.environ/CLOUDFLARE_ACCOUNT_ID}/ai/run",
                    "api_key": "os.environ/CLOUDFLARE_API_KEY"
                }
            },
            {
                "model_name": "hive-worker-tier3",
                "litellm_params": {
                    "model": "groq/llama3-70b-8192",
                    "api_key": "os.environ/GROQ_API_KEY",
                    "rpm": 30,
                    "tpm": 40000
                }
            },
            {
                "model_name": "hive-worker-tier3",
                "litellm_params": {
                    "model": "gemini/gemini-1.5-flash-latest",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "rpm": 15,
                    "tpm": 250000
                }
            },

            # =================================================================
            # TIER 4: HIVE SLM (Distributed Cluster)
            # Strat: Exo Cluster (Local/P2P)
            # =================================================================
            {
                "model_name": "hive-slm",
                "litellm_params": {
                    "model": "openai/exo-cluster", # Virtual name
                    "api_base": "http://host.docker.internal:52415/v1",
                    "api_key": "sk-exo-local", # Dummy key required by some clients
                    "tpm": 100000
                }
            }
        ],
        "router_settings": {
            "routing_strategy": "usage-based-routing-v2",
            "redis_host": "redis",
            "redis_port": 6379,
            "enable_pre_call_checks": True
        },
        "general_settings": {
            "master_key": "os.environ/LITELLM_MASTER_KEY",
            "alerting": ["slack"]
        },
        "litellm_settings": {
            "cache": True,
            "cache_type": "redis",
            "redis_host": "redis",
            "redis_port": 6379,
            "callbacks": ["helicone"]
        }
    }

    output_path = "config.yaml"
    with open(output_path, "w") as f:
        yaml.dump(config, f, sort_keys=False)
    print(f"Successfully generated {output_path}")

if __name__ == "__main__":
    generate_config()
