"""
Intelligent Router for AI Gateway
Analyzes tasks and routes to appropriate model tier with fallback handling.
"""
import json
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class TaskComplexity(Enum):
    SIMPLE = "simple"      # Quick answers, summaries, simple translations
    MODERATE = "moderate"  # General coding, explanations, analysis
    COMPLEX = "complex"    # Complex reasoning, architecture, debugging
    CREATIVE = "creative"  # Writing, design, creative tasks

class TaskType(Enum):
    CODE = "code"
    ANALYSIS = "analysis"
    WRITING = "writing"
    CHAT = "chat"
    MATH = "math"
    GENERAL = "general"

@dataclass
class RoutingDecision:
    model_tier: str
    priority_models: List[str]
    fallback_chain: List[str]
    reasoning: str
    estimated_tokens: int

class IntelligentRouter:
    """
    Routes requests to appropriate models based on task analysis.
    
    Model Tiers:
    - hive-architect: Complex reasoning, architecture, difficult coding
    - hive-worker: General tasks, standard coding, analysis
    - hive-swarm: Simple tasks, high-volume, quick responses
    - hive-slm: Local/privacy mode
    """
    
    # Keywords that indicate complexity
    COMPLEXITY_INDICATORS = {
        TaskComplexity.COMPLEX: [
            "architect", "design pattern", "system design", "optimize", "refactor",
            "complex", "algorithm", "performance", "scalability", "distributed",
            "debug", "troubleshoot", "analyze error", "explain why",
            "best practice", "trade-off", "tradeoff", "compare", "evaluate",
            "integrate", "migration", "upgrade", "modernize",
        ],
        TaskComplexity.CREATIVE: [
            "write", "create", "generate", "draft", "compose",
            "story", "blog", "article", "email", "documentation",
            "creative", "design", "proposal", "pitch",
        ],
        TaskComplexity.SIMPLE: [
            "quick", "simple", "brief", "short", "summarize", "summary",
            "what is", "define", "explain briefly", "one sentence",
            "translate", "convert", "format",
        ]
    }
    
    TASK_TYPE_INDICATORS = {
        TaskType.CODE: [
            "code", "function", "class", "method", "api", "endpoint",
            "bug", "error", "exception", "syntax", "compile", "runtime",
            "python", "javascript", "typescript", "rust", "go", "java",
            "sql", "query", "database", "schema", "migration",
            "test", "unit test", "integration", "mock", "fixture",
            "refactor", "clean code", "lint", "format", "ci/cd",
        ],
        TaskType.ANALYSIS: [
            "analyze", "analysis", "evaluate", "assess", "review",
            "data", "metrics", "performance", "benchmark", "profile",
            "compare", "contrast", "pros and cons", "trade-off",
        ],
        TaskType.MATH: [
            "calculate", "compute", "solve", "equation", "formula",
            "math", "statistics", "probability", "algorithm",
        ],
        TaskType.WRITING: [
            "write", "draft", "compose", "document", "readme",
            "blog", "article", "email", "message", "copy",
        ]
    }
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        # Model priority within each tier - must match LiteLLM config.yaml model names
        self.tier_priorities = {
            "hive-architect": [
                "zai-glm-4.7",              # Z.ai GLM-4.7 for complex reasoning
                "kimi-coding",              # Kimi for coding
                "gemini-pro",               # Gemini Pro
                "cerebras-llama-3.3-70b",   # Cerebras fallback
            ],
            "hive-worker": [
                "hive-worker",              # Load-balanced tier
                "groq-llama-3.3-70b",       # Groq fast inference
                "mistral-large",            # Mistral
                "gemini-flash",             # Direct Gemini
            ],
            "hive-swarm": [
                "hive-swarm",               # Load-balanced tier
                "groq-llama-3.1-8b",        # Fastest Groq
                "gemini-flash",             # High quota Gemini
                "openrouter-free",          # Free tier
            ],
            "hive-slm": [
                "hive-slm",                 # Exo cluster
            ]
        }
    
    def analyze_task(self, messages: List[Dict]) -> Tuple[TaskComplexity, TaskType, str]:
        """
        Analyze the task to determine complexity and type.
        Returns: (complexity, task_type, reasoning)
        """
        # Combine all user messages for analysis
        text = " ".join([
            m.get("content", "").lower() 
            for m in messages 
            if m.get("role") == "user"
        ])
        
        # Very short messages (< 30 chars) are simple greetings/questions
        if len(text.strip()) < 30:
            return TaskComplexity.SIMPLE, TaskType.GENERAL, "Short greeting/simple query"
        
        # Count complexity indicators
        complexity_scores = {complexity: 0 for complexity in TaskComplexity}
        for complexity, indicators in self.COMPLEXITY_INDICATORS.items():
            for indicator in indicators:
                if indicator in text:
                    complexity_scores[complexity] += 1
        
        # Count task type indicators
        type_scores = {task_type: 0 for task_type in TaskType}
        for task_type, indicators in self.TASK_TYPE_INDICATORS.items():
            for indicator in indicators:
                if indicator in text:
                    type_scores[task_type] += 1
        
        # Determine complexity
        if complexity_scores[TaskComplexity.COMPLEX] > 0:
            complexity = TaskComplexity.COMPLEX
        elif complexity_scores[TaskComplexity.CREATIVE] > 0:
            complexity = TaskComplexity.CREATIVE
        elif complexity_scores[TaskComplexity.SIMPLE] > 0:
            complexity = TaskComplexity.SIMPLE
        else:
            complexity = TaskComplexity.MODERATE
        
        # Determine task type - default to GENERAL, not max score
        if type_scores.get(TaskType.CODE, 0) > 1:
            task_type = TaskType.CODE
        elif type_scores.get(TaskType.ANALYSIS, 0) > 1:
            task_type = TaskType.ANALYSIS
        elif type_scores.get(TaskType.MATH, 0) > 0:
            task_type = TaskType.MATH
        elif type_scores.get(TaskType.WRITING, 0) > 1:
            task_type = TaskType.WRITING
        else:
            task_type = TaskType.GENERAL
        
        # Generate reasoning
        reasoning_parts = []
        if complexity_scores[complexity] > 0:
            matched = [i for i in self.COMPLEXITY_INDICATORS[complexity] if i in text][:3]
            reasoning_parts.append(f"{complexity.value}: {matched}")
        if type_scores[task_type] > 0:
            matched = [i for i in self.TASK_TYPE_INDICATORS.get(task_type, []) if i in text][:3]
            if matched:
                reasoning_parts.append(f"{task_type.value}: {matched}")
        
        reasoning = "; ".join(reasoning_parts) if reasoning_parts else "General task"
        
        return complexity, task_type, reasoning
    
    def route(self, messages: List[Dict], preferred_tier: Optional[str] = None) -> RoutingDecision:
        """
        Route a request to the appropriate model tier.
        
        Args:
            messages: List of message dicts with role and content
            preferred_tier: Optional override (hive-architect, hive-worker, hive-swarm, hive-slm)
        
        Returns:
            RoutingDecision with model selection and fallback chain
        """
        complexity, task_type, reasoning = self.analyze_task(messages)
        
        # Determine tier
        if preferred_tier:
            tier = preferred_tier
            reasoning += f" (User preferred: {tier})"
        elif complexity == TaskComplexity.COMPLEX or task_type == TaskType.CODE:
            tier = "hive-architect"
        elif complexity == TaskComplexity.SIMPLE:
            tier = "hive-swarm"
        else:
            tier = "hive-worker"
        
        # Get priority models for this tier
        priority_models = self.tier_priorities.get(tier, [tier])
        
        # Build full fallback chain (current tier + lower tiers)
        fallback_chain = priority_models.copy()
        
        # Add lower tier fallbacks if current tier fails
        tier_order = ["hive-architect", "hive-worker", "hive-swarm"]
        if tier in tier_order:
            current_idx = tier_order.index(tier)
            for lower_tier in tier_order[current_idx + 1:]:
                fallback_chain.extend(self.tier_priorities.get(lower_tier, []))
        
        # Estimate token usage based on input
        total_chars = sum(len(m.get("content", "")) for m in messages)
        estimated_tokens = min(total_chars // 4 + 500, 4000)  # Rough estimate
        
        return RoutingDecision(
            model_tier=tier,
            priority_models=priority_models,
            fallback_chain=fallback_chain,
            reasoning=f"{complexity.value} {task_type.value} task → {tier}. {reasoning}",
            estimated_tokens=estimated_tokens
        )
    
    def get_model_config(self, model_name: str) -> Dict:
        """Get LiteLLM configuration for a specific model."""
        # This would integrate with your config.yaml models
        return {
            "model": model_name,
            "timeout": 60,
            "retry": 2,
        }


# Singleton instance
_router = None

def get_router(config: Optional[Dict] = None) -> IntelligentRouter:
    """Get or create the router singleton."""
    global _router
    if _router is None:
        _router = IntelligentRouter(config)
    return _router
