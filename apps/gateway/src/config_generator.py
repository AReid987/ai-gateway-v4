"""
Generate LiteLLM config with load-balanced model groups.
Each tier is a model group with multiple backends for automatic failover.
"""
import requests
import yaml
import os

def fetch_openrouter_free_models():
    """Fetches free models from OpenRouter."""
    try:
        response = requests.get("https://openrouter.ai/api/v1/models", timeout=10)
        if response.status_code != 200:
            return []
        
        all_models = response.json().get("data", [])
        free_models = []
        
        for m in all_models:
            pricing = m.get("pricing", {})
            if float(pricing.get("prompt", 0)) == 0 and float(pricing.get("completion", 0)) == 0:
                if "deprecated" not in m.get("id", "").lower():
                    free_models.append(m)
        
        free_models.sort(key=lambda x: x.get("context_length", 0), reverse=True)
        return free_models
    except Exception as e:
        print(f"Warning: Could not fetch OpenRouter models: {e}")
        return []

def generate_config():
    """Generate LiteLLM config with load-balanced tiers."""
    
    # Fetch fresh OpenRouter free models
    free_models = fetch_openrouter_free_models()
    best_free = free_models[0]["id"] if free_models else "google/gemini-2.0-flash-exp:free"
    
    config = {
        "model_list": [
            # =================================================================
            # TIER 1: HIVE ARCHITECT - Premium Complex Tasks
            # Load balanced: Z.ai GLM-4.7 → Gemini Pro → Kimi → Cerebras
            # =================================================================
            {
                "model_name": "hive-architect",
                "litellm_params": {
                    "model": "openai/glm-4.7",
                    "api_base": "https://api.z.ai/api/paas/v4",
                    "api_key": "os.environ/ZAI_API_KEY",
                    "timeout": 90,
                    "rpm": 5,
                }
            },
            {
                "model_name": "hive-architect",
                "litellm_params": {
                    "model": "gemini/gemini-1.5-pro-latest",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "timeout": 120,
                    "rpm": 2,
                }
            },
            {
                "model_name": "hive-architect",
                "litellm_params": {
                    "model": "openai/moonshot-v1-8k",
                    "api_base": "https://api.moonshot.ai/v1",
                    "api_key": "os.environ/KIMI_API_KEY",
                    "timeout": 120,
                    "rpm": 3,
                }
            },
            {
                "model_name": "hive-architect",
                "litellm_params": {
                    "model": "cerebras/llama-3.3-70b",
                    "api_key": "os.environ/CEREBRAS_API_KEY",
                    "timeout": 60,
                    "rpm": 10,
                }
            },
            
            # =================================================================
            # TIER 2: HIVE WORKER - Balanced General Tasks
            # Load balanced: Gemini Flash → Groq 70B → Mistral → OpenRouter
            # =================================================================
            {
                "model_name": "hive-worker",
                "litellm_params": {
                    "model": "gemini/gemini-1.5-flash-latest",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "timeout": 60,
                    "rpm": 15,
                }
            },
            {
                "model_name": "hive-worker",
                "litellm_params": {
                    "model": "groq/llama-3.3-70b-versatile",
                    "api_key": "os.environ/GROQ_API_KEY",
                    "timeout": 45,
                    "rpm": 30,
                }
            },
            {
                "model_name": "hive-worker",
                "litellm_params": {
                    "model": "mistral/mistral-large-latest",
                    "api_key": "os.environ/MISTRAL_API_KEY",
                    "timeout": 60,
                    "rpm": 5,
                }
            },
            {
                "model_name": "hive-worker",
                "litellm_params": {
                    "model": f"openrouter/{best_free}",
                    "api_key": "os.environ/OPENROUTER_API_KEY",
                    "timeout": 60,
                    "rpm": 10,
                }
            },
            
            # =================================================================
            # TIER 3: HIVE SWARM - Fast/Cheap High Volume
            # Load balanced: Groq 8B → Gemini Flash 8B → OpenRouter Free
            # =================================================================
            {
                "model_name": "hive-swarm",
                "litellm_params": {
                    "model": "groq/llama-3.1-8b-instant",
                    "api_key": "os.environ/GROQ_API_KEY",
                    "timeout": 30,
                    "rpm": 100,
                }
            },
            {
                "model_name": "hive-swarm",
                "litellm_params": {
                    "model": "gemini/gemini-1.5-flash-8b",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "timeout": 30,
                    "rpm": 30,
                }
            },
            {
                "model_name": "hive-swarm",
                "litellm_params": {
                    "model": "openrouter/google/gemini-flash-1.5-8b:free",
                    "api_key": "os.environ/OPENROUTER_API_KEY",
                    "timeout": 30,
                    "rpm": 20,
                }
            },
            
            # =================================================================
            # TIER 4: HIVE SLM - Local/Edge Inference
            # =================================================================
            {
                "model_name": "hive-slm",
                "litellm_params": {
                    "model": "openai/exo-cluster",
                    "api_base": "http://localhost:52415/v1",
                    "api_key": "sk-exo-local",
                    "timeout": 120,
                }
            },
            
            # =================================================================
            # DIRECT MODEL ACCESS (for specific provider calls)
            # =================================================================
            {
                "model_name": "gemini-pro",
                "litellm_params": {
                    "model": "gemini/gemini-1.5-pro-latest",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "rpm": 2,
                }
            },
            {
                "model_name": "gemini-flash",
                "litellm_params": {
                    "model": "gemini/gemini-1.5-flash-latest",
                    "api_key": "os.environ/GEMINI_API_KEY",
                    "rpm": 15,
                }
            },
            {
                "model_name": "zai-glm-4.7",
                "litellm_params": {
                    "model": "openai/glm-4.7",
                    "api_base": "https://api.z.ai/api/paas/v4",
                    "api_key": "os.environ/ZAI_API_KEY",
                    "rpm": 5,
                }
            },
            {
                "model_name": "zai-glm-4.5-air",
                "litellm_params": {
                    "model": "openai/glm-4.5-air",
                    "api_base": "https://api.z.ai/api/paas/v4",
                    "api_key": "os.environ/ZAI_API_KEY",
                    "rpm": 10,
                }
            },
            {
                "model_name": "kimi-coding",
                "litellm_params": {
                    "model": "openai/moonshot-v1-8k",
                    "api_base": "https://api.moonshot.ai/v1",
                    "api_key": "os.environ/KIMI_API_KEY",
                    "rpm": 3,
                }
            },
            {
                "model_name": "cerebras-llama-3.3-70b",
                "litellm_params": {
                    "model": "cerebras/llama-3.3-70b",
                    "api_key": "os.environ/CEREBRAS_API_KEY",
                    "rpm": 10,
                }
            },
            {
                "model_name": "groq-llama-3.3-70b",
                "litellm_params": {
                    "model": "groq/llama-3.3-70b-versatile",
                    "api_key": "os.environ/GROQ_API_KEY",
                    "rpm": 30,
                }
            },
            {
                "model_name": "groq-llama-3.1-8b",
                "litellm_params": {
                    "model": "groq/llama-3.1-8b-instant",
                    "api_key": "os.environ/GROQ_API_KEY",
                    "rpm": 100,
                }
            },
            {
                "model_name": "mistral-large",
                "litellm_params": {
                    "model": "mistral/mistral-large-latest",
                    "api_key": "os.environ/MISTRAL_API_KEY",
                    "rpm": 5,
                }
            },
            {
                "model_name": "openrouter-free",
                "litellm_params": {
                    "model": f"openrouter/{best_free}",
                    "api_key": "os.environ/OPENROUTER_API_KEY",
                    "rpm": 10,
                }
            },
        ],
        
        # =================================================================
        # ROUTER SETTINGS - Intelligent load balancing
        # =================================================================
        "router_settings": {
            "routing_strategy": "usage-based-routing-v2",
            "enable_pre_call_checks": True,
            "timeout": 60,
            "num_retries": 2,
            # Redis for distributed rate limit tracking
            "redis_host": os.getenv("REDIS_HOST", "localhost"),
            "redis_port": int(os.getenv("REDIS_PORT", "6379")),
            "redis_password": os.getenv("REDIS_PASSWORD", None),
        },
        
        # =================================================================
        # GENERAL SETTINGS
        # =================================================================
        "general_settings": {
            "master_key": os.getenv("LITELLM_MASTER_KEY", "sk-litellm-local"),
            "proxy_batch_write_at": 1,
            "database_url": os.getenv("DATABASE_URL", None),
        },
        
        # =================================================================
        # LITELLM SETTINGS - Caching & Observability
        # =================================================================
        "litellm_settings": {
            "cache": True,
            "cache_type": "redis",
            "redis_host": os.getenv("REDIS_HOST", "localhost"),
            "redis_port": int(os.getenv("REDIS_PORT", "6379")),
            "redis_password": os.getenv("REDIS_PASSWORD", None),
            "set_verbose": False,
            "num_retries": 2,
            "request_timeout": 60,
            # Callbacks for observability
            "success_callback": ["helicone"] if os.getenv("HELICONE_API_KEY") else [],
            "failure_callback": ["helicone"] if os.getenv("HELICONE_API_KEY") else [],
        },
    }
    
    # Write config
    output_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(output_path, "w") as f:
        yaml.dump(config, f, sort_keys=False, default_flow_style=False)
    
    print(f"✓ Generated {output_path}")
    print("\n📊 Model Tiers (Load Balanced):")
    print("  🧠 hive-architect: Z.ai GLM-4.7 → Gemini Pro → Kimi → Cerebras")
    print("  ⚡ hive-worker: Gemini Flash → Groq 70B → Mistral → OpenRouter")
    print("  🚀 hive-swarm: Groq 8B → Gemini Flash 8B → OpenRouter Free")
    print("  💻 hive-slm: Exo Cluster (local)")
    print("\n🎯 Usage:")
    print("  - Send request with model='auto' for intelligent routing")
    print("  - Or use model='hive-architect' / 'hive-worker' / 'hive-swarm'")
    print("  - Or use specific model: 'gemini-pro', 'zai-glm-4.7', etc.")

if __name__ == "__main__":
    generate_config()
