from typing import List, Dict, Any
import asyncio
from litellm import completion
from .messaging import AsyncMessenger
from .quota import ZaiQuotaManager, KimiQuotaManager
from brain.episodic import EpisodicMemory
import json
import random

class Orchestrator:
    def __init__(self):
        self.messenger = AsyncMessenger()
        self.zai_quota = ZaiQuotaManager()
        self.kimi_quota = KimiQuotaManager()
        self.memory = EpisodicMemory()

    async def _select_architect_model(self) -> str:
        """
        Selects the best Architect model based on Load Balancing (Round-Robin / Random).
        Tier 1 Pool: Kimi, Z.ai, Gemini.
        # TODO: Refactor hardcoded model list to use `litellm-config.yaml` or dynamic provider discovery.
        """
        candidates = []

        # Check Quotas for constrained models
        if await self.kimi_quota.can_use_kimi():
            candidates.append("hive-architect-kimi")

        if await self.zai_quota.can_use_zai():
            candidates.append("hive-architect-zai")

        # Gemini is assumed to be high-quota / always available as fallback/peer
        candidates.append("hive-architect")

        selected = random.choice(candidates)
        print(f"[Orchestrator] Load Balancing: Selected {selected} from {candidates}")
        return selected

    async def decompose_and_delegate(self, task_prompt: str) -> Dict[str, Any]:
        """
        1. Recalls relevant context (Golden Rules) from Brain.
        2. Analyzes task complexity using the Architect (Z.ai or Cloud).
        3. Decomposes into subtasks if complex.
        4. Delegates subtasks to the SLM Cluster (Exo).
        5. Aggregates results.
        """

        # Step 0a: Recall Golden Rules
        golden_rules = self.memory.get_golden_rules()
        context_str = "\n".join(golden_rules) if golden_rules else "No prior rules."

        # Step 0b: Select Architect Model
        architect_model = await self._select_architect_model()
        print(f"[Orchestrator] Selected Architect: {architect_model}")

        # Step 1: Architect Analysis & Decomposition
        print(f"[Orchestrator] Analyzing task: {task_prompt[:50]}...")
        decomposition_prompt = f"""
        Analyze the following coding task.
        Context/Golden Rules from Memory:
        {context_str}

        If it is simple, return a JSON with a single step.
        If it is complex, break it down into independent subtasks that can be executed by specialized SLMs (e.g. Code Gen, Docs, Tests).

        Task: {task_prompt}

        Return JSON format:
        {{
            "complexity": "simple|complex",
            "subtasks": [
                {{"id": "1", "role": "coder", "prompt": "..."}},
                {{"id": "2", "role": "tester", "prompt": "..."}}
            ]
        }}
        """

        # Call Hive Architect (Cloud/Z.ai)
        response = completion(
            model=architect_model,
            messages=[{"role": "user", "content": decomposition_prompt}],
            response_format={"type": "json_object"}
        )

        # If we used a quota-managed model, record usage
        if architect_model == "hive-architect-zai":
            await self.zai_quota.record_usage()
        elif architect_model == "hive-architect-kimi":
            await self.kimi_quota.record_usage()

        # TODO: Implement robust error handling for JSON parsing failures.
        # Current implementation assumes valid JSON and will crash on malformed output.
        plan = json.loads(response.choices[0].message.content)

        if plan['complexity'] == 'simple':
            # Execute directly on Worker
            return await self._execute_subtask(plan['subtasks'][0], model="hive-worker")

        # Step 2: Parallel Delegation to SLMs
        print(f"[Orchestrator] Delegating {len(plan['subtasks'])} subtasks to Exo Cluster...")
        results = await asyncio.gather(
            *[self._execute_subtask(task, model="hive-slm") for task in plan['subtasks']]
        )

        # Step 3: Synthesis
        final_summary = {
            "task": task_prompt,
            "plan": plan,
            "results": results
        }

        # Publish completion event
        await self.messenger.publish("agent.events", {"type": "TOPIC_COMPLETE", "payload": final_summary})
        return final_summary

    async def _execute_subtask(self, subtask: Dict, model: str) -> Dict:
        """Executes a single subtask on the specified model tier."""
        try:
            print(f"[Orchestrator] Executing Subtask {subtask['id']} on {model}")
            # TODO: Implement retry logic for network failures or model errors.
            response = completion(
                model=model,
                messages=[{"role": "user", "content": subtask['prompt']}]
            )
            return {
                "id": subtask['id'],
                "status": "success",
                "output": response.choices[0].message.content
            }
        except Exception as e:
            return {
                "id": subtask['id'],
                "status": "error",
                "error": str(e)
            }
