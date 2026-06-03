from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from orchestrator import Orchestrator
from router import get_router, RoutingDecision
import os
from typing import List, Dict, Any, Optional
import asyncio
import json

# Load .env from the gateway directory
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
if os.path.exists(env_path):
    load_dotenv(env_path)
    print(f"✓ Loaded .env from {env_path}")
else:
    load_dotenv()
    print("⚠ .env file not found, using environment variables")

app = FastAPI(title="AI Gateway V4", version="4.0.0")
orchestrator = Orchestrator()
router = get_router()

# Initialize LiteLLM Router
litellm_router = None
try:
    import yaml
    from litellm import Router as LiteLLMRouter
    
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            litellm_config = yaml.safe_load(f)
        
        # Initialize LiteLLM Router with model list
        litellm_router = LiteLLMRouter(
            model_list=litellm_config.get('model_list', []),
            routing_strategy="usage-based-routing-v2",
            num_retries=2,
            timeout=60,
        )
        
        print(f"✓ LiteLLM Router initialized with {len(litellm_config.get('model_list', []))} models")
    else:
        print(f"⚠ Config file not found at {config_path}")
    
except Exception as e:
    print(f"⚠ LiteLLM Router init error: {e}")
    import traceback
    traceback.print_exc()

# Log configured providers on startup
@app.on_event("startup")
async def startup_event():
    providers = {
        "Gemini": bool(os.getenv("GEMINI_API_KEY")),
        "Z.ai": bool(os.getenv("ZAI_API_KEY")),
        "Kimi": bool(os.getenv("KIMI_API_KEY")),
        "Cerebras": bool(os.getenv("CEREBRAS_API_KEY")),
        "Groq": bool(os.getenv("GROQ_API_KEY")),
        "Mistral": bool(os.getenv("MISTRAL_API_KEY")),
        "OpenRouter": bool(os.getenv("OPENROUTER_API_KEY")),
        "HuggingFace": bool(os.getenv("HUGGINGFACE_API_KEY")),
        "GitHub": bool(os.getenv("GITHUB_MODELS_API_KEY")),
    }
    active = [name for name, configured in providers.items() if configured]
    print(f"\n{'='*60}")
    print(f"🚀 AI Gateway V4 Started")
    print(f"{'='*60}")
    print(f"✓ Active providers ({len(active)}): {', '.join(active)}")
    print(f"🧠 Tiers: architect → worker → swarm → slm")
    print(f"📡 Endpoint: http://localhost:4000")
    print(f"{'='*60}\n")

class TaskRequest(BaseModel):
    task: str

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: Optional[str] = None  # Optional: specific model or tier
    messages: List[ChatMessage]
    stream: bool = False
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = None
    fallback: Optional[bool] = True
    intent: Optional[str] = None  # "code", "analysis", "creative", "quick"

# Model mapping for backward compatibility
MODEL_ALIASES = {
    "gpt-4": "hive-architect",
    "gpt-4o": "hive-architect",
    "gpt-4o-mini": "hive-worker",
    "gpt-3.5-turbo": "hive-swarm",
    "gemini-pro": "gemini-pro",
    "gemini-flash": "gemini-flash",
    "glm-4.7": "zai-glm-4.7",
    "glm-4.5-air": "zai-glm-4.5-air",
    "kimi": "kimi-coding",
    "cerebras": "cerebras-llama-3.3-70b",
    "groq": "groq-llama-3.3-70b",
    "mistral": "mistral-large",
    "architect": "hive-architect",
    "worker": "hive-worker",
    "swarm": "hive-swarm",
    "slm": "hive-slm",
}

@app.get("/")
@app.get("/health")
def health_check():
    return {
        "status": "ok", 
        "service": "gateway", 
        "version": "4.0.0",
        "features": ["intelligent-routing", "fallback", "streaming"],
        "tiers": {
            "hive-architect": "Complex tasks, coding, architecture",
            "hive-worker": "General tasks, balanced",
            "hive-swarm": "Simple tasks, high volume",
            "hive-slm": "Local inference"
        }
    }

@app.get("/v1/models")
def list_models():
    return {
        "data": [
            {"id": "hive-architect", "object": "model", "owned_by": "gateway", 
             "description": "Premium routing tier - complex reasoning & coding"},
            {"id": "hive-worker", "object": "model", "owned_by": "gateway",
             "description": "Balanced routing tier - general tasks"},
            {"id": "hive-swarm", "object": "model", "owned_by": "gateway",
             "description": "Fast routing tier - simple, high-volume tasks"},
            {"id": "hive-slm", "object": "model", "owned_by": "gateway",
             "description": "Local inference tier - privacy/edge"},
            {"id": "gemini-pro", "object": "model", "owned_by": "google"},
            {"id": "gemini-flash", "object": "model", "owned_by": "google"},
            {"id": "zai-glm-4.7", "object": "model", "owned_by": "z.ai"},
            {"id": "zai-glm-4.5-air", "object": "model", "owned_by": "z.ai"},
            {"id": "kimi-coding", "object": "model", "owned_by": "moonshot"},
            {"id": "cerebras-llama-3.3-70b", "object": "model", "owned_by": "cerebras"},
            {"id": "groq-llama-3.3-70b", "object": "model", "owned_by": "groq"},
            {"id": "groq-llama-3.1-8b", "object": "model", "owned_by": "groq"},
            {"id": "mistral-large", "object": "model", "owned_by": "mistral"},
            {"id": "openrouter-free", "object": "model", "owned_by": "openrouter"},
        ]
    }

@app.post("/chat/completions")
@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """
    OpenAI-compatible chat completions with intelligent routing.
    """
    global request_count
    request_count += 1
    
    try:
        messages = [{"role": m.role, "content": m.content} for m in request.messages]
        
        # Determine routing
        model_input = request.model or "auto"
        
        if model_input in MODEL_ALIASES:
            model_input = MODEL_ALIASES[model_input]
        
        is_tier = model_input in ["hive-architect", "hive-worker", "hive-swarm", "hive-slm", "auto"]
        
        if is_tier:
            tier = None if model_input == "auto" else model_input
            routing = router.route(messages, preferred_tier=tier)
            
            print(f"[Router] {routing.reasoning}")
            print(f"[Router] Priority: {routing.priority_models}")
            
            model = routing.priority_models[0] if routing.priority_models else "hive-worker"
            fallback_models = routing.fallback_chain[1:] if len(routing.fallback_chain) > 1 else None
        else:
            model = model_input
            routing = None
            fallback_models = None
        
        # Build kwargs
        kwargs = {
            "model": model,
            "messages": messages,
            "stream": request.stream,
            "temperature": request.temperature,
        }
        
        if request.max_tokens:
            kwargs["max_tokens"] = request.max_tokens
        
        # Use LiteLLM Router or direct completion
        if litellm_router is None:
            raise HTTPException(status_code=500, detail="LiteLLM Router not initialized")
        
        if request.stream:
            async def stream_response():
                last_error = None
                
                # Try each model in priority order
                models_to_try = [model]
                if fallback_models and request.fallback:
                    models_to_try.extend(fallback_models[:3])
                
                for try_model in models_to_try:
                    try:
                        kwargs["model"] = try_model
                        
                        # Send routing info on first attempt
                        if routing and try_model == model:
                            info_chunk = {
                                "choices": [{"delta": {"content": ""}}],
                                "gateway_info": {
                                    "routed_to": try_model,
                                    "tier": routing.model_tier,
                                    "reasoning": routing.reasoning
                                }
                            }
                            yield f"data: {json.dumps(info_chunk)}\n\n"
                        elif try_model != model:
                            # Notify of fallback
                            fallback_chunk = {
                                "choices": [{"delta": {"content": ""}}],
                                "gateway_info": {
                                    "fallback_to": try_model,
                                    "reason": "Primary model failed"
                                }
                            }
                            yield f"data: {json.dumps(fallback_chunk)}\n\n"
                        
                        # Stream from router
                        response = await litellm_router.acompletion(**kwargs)
                        async for chunk in response:
                            chunk_dict = chunk.dict() if hasattr(chunk, 'dict') else chunk
                            yield f"data: {json.dumps(chunk_dict)}\n\n"
                        yield "data: [DONE]\n\n"
                        return
                        
                    except Exception as e:
                        print(f"[Router] Model {try_model} failed: {e}")
                        last_error = e
                        continue
                
                # All models failed
                print(f"[Router] All models failed")
                error_chunk = {"error": f"All models failed. Last error: {last_error}"}
                yield f"data: {json.dumps(error_chunk)}\n\n"
            
            from fastapi.responses import StreamingResponse
            return StreamingResponse(
                stream_response(),
                media_type="text/event-stream"
            )
        else:
            # Non-streaming with fallback
            last_error = None
            models_to_try = [model]
            if fallback_models and request.fallback:
                models_to_try.extend(fallback_models[:3])
            
            for try_model in models_to_try:
                try:
                    kwargs["model"] = try_model
                    response = await litellm_router.acompletion(**kwargs)
                    
                    if routing and isinstance(response, dict):
                        response["gateway_info"] = {
                            "routed_to": try_model,
                            "tier": routing.model_tier,
                            "reasoning": routing.reasoning,
                            "fallback_used": try_model != model
                        }
                    
                    return response
                    
                except Exception as e:
                    print(f"[Router] Model {try_model} failed: {e}")
                    last_error = e
                    continue
            
            # All models failed
            raise HTTPException(status_code=500, detail=f"All models failed. Last error: {last_error}")
            
    except Exception as e:
        print(f"[Router] Outer error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/orchestrate")
async def orchestrate_task(request: TaskRequest):
    try:
        result = await orchestrator.decompose_and_delegate(request.task)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/providers/status")
async def providers_status():
    providers = {
        "gemini": bool(os.getenv("GEMINI_API_KEY")),
        "zai": bool(os.getenv("ZAI_API_KEY")),
        "kimi": bool(os.getenv("KIMI_API_KEY")),
        "cerebras": bool(os.getenv("CEREBRAS_API_KEY")),
        "groq": bool(os.getenv("GROQ_API_KEY")),
        "mistral": bool(os.getenv("MISTRAL_API_KEY")),
        "openrouter": bool(os.getenv("OPENROUTER_API_KEY")),
    }
    return {
        "configured": providers,
        "total": len(providers),
        "active": sum(1 for v in providers.values() if v)
    }

@app.post("/router/analyze")
async def analyze_routing(request: ChatRequest):
    messages = [{"role": m.role, "content": m.content} for m in request.messages]
    
    model_input = request.model or "auto"
    if model_input in MODEL_ALIASES:
        model_input = MODEL_ALIASES[model_input]
    
    is_tier = model_input in ["hive-architect", "hive-worker", "hive-swarm", "hive-slm", "auto"]
    
    if is_tier:
        tier = None if model_input == "auto" else model_input
        routing = router.route(messages, preferred_tier=tier)
        return {
            "routing": {
                "tier": routing.model_tier,
                "selected_model": routing.priority_models[0] if routing.priority_models else None,
                "priority_models": routing.priority_models,
                "fallback_chain": routing.fallback_chain,
                "reasoning": routing.reasoning,
            }
        }
    else:
        return {
            "routing": {
                "tier": "direct",
                "selected_model": model_input,
                "reasoning": "Direct model selection",
            }
        }

# -----------------------------------------------------------------------------
# Metrics tracking
# -----------------------------------------------------------------------------
request_count = 0
total_tokens_in = 0
total_tokens_out = 0
total_cost = 0.0

# -----------------------------------------------------------------------------
# Admin Endpoints for TUI
# -----------------------------------------------------------------------------

@app.get("/metrics")
async def get_metrics():
    """Get usage metrics for TUI dashboard."""
    global request_count, total_tokens_in, total_tokens_out, total_cost
    return {
        "requests": request_count,
        "tokens_in": total_tokens_in,
        "tokens_out": total_tokens_out,
        "cost": round(total_cost, 4),
    }

@app.get("/admin/config")
async def get_admin_config():
    """Get gateway configuration for TUI editor."""
    return {
        "tiers": {
            "hive-architect": ["zai-glm-4.7", "kimi-coding", "gemini-pro", "cerebras-llama-3.3-70b"],
            "hive-worker": ["hive-worker", "groq-llama-3.3-70b", "mistral-large", "gemini-flash"],
            "hive-swarm": ["hive-swarm", "groq-llama-3.1-8b", "gemini-flash", "openrouter-free"],
        },
        "routing_strategy": "usage-based-routing-v2",
        "num_retries": 2,
        "timeout": 60,
    }

@app.post("/admin/config")
async def set_admin_config(config: dict):
    """Update gateway configuration from TUI."""
    # For now just log the config - in production this would update the router
    print(f"[Admin] Config update received: {config}")
    return {"ok": True, "message": "Config received (not persisted in dev mode)"}

@app.get("/metrics")
async def get_metrics():
    """Get usage metrics for TUI dashboard."""
    # Placeholder metrics - in production this would track actual usage
    return {
        "requests": 0,
        "tokens": 0,
        "cost": 0.0,
        "latency": 0,
    }

# -----------------------------------------------------------------------------
# Entry
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=4000)
