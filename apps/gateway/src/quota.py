import time
import os
import redis.asyncio as aioredis

class ZaiQuotaManager:
    def __init__(self):
        self.host = os.getenv("REDIS_HOST", "redis")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        self.redis = aioredis.from_url(f"redis://{self.host}:{self.port}", decode_responses=True)
        self.key = "zai:usage:5h"
        self.limit = 120
        self.window_seconds = 5 * 60 * 60  # 5 hours

    async def can_use_zai(self) -> bool:
        """
        Checks if Z.ai is within quota using a sliding window.
        """
        now = time.time()
        window_start = now - self.window_seconds

        async with self.redis.pipeline(transaction=True) as pipe:
            # 1. Remove timestamps older than the window
            pipe.zremrangebyscore(self.key, 0, window_start)
            # 2. Count limits in current window
            pipe.zcard(self.key)
            results = await pipe.execute()

        current_usage = results[1]
        print(f"[Quota] Z.ai Usage: {current_usage}/{self.limit} (Last 5h)")

        return current_usage < self.limit

    async def record_usage(self):
        """
        Records a request to Z.ai.
        """
        now = time.time()
        # Add current timestamp to sorted set. Score = timestamp, Member = timestamp (as str unique)
        await self.redis.zadd(self.key, {str(now): now})
        # Set expiry for the whole key to ensure cleanup if idle
        await self.redis.expire(self.key, self.window_seconds + 60)

class KimiQuotaManager:
    def __init__(self):
        self.host = os.getenv("REDIS_HOST", "redis")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        self.redis = aioredis.from_url(f"redis://{self.host}:{self.port}", decode_responses=True)
        self.key = "kimi:usage:2h"
        self.limit = 200
        self.window_seconds = 2 * 60 * 60  # 2 hours

    async def can_use_kimi(self) -> bool:
        """
        Checks if Kimi is within quota (200 req / 2h).
        """
        now = time.time()
        window_start = now - self.window_seconds

        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.zremrangebyscore(self.key, 0, window_start)
            pipe.zcard(self.key)
            results = await pipe.execute()

        current_usage = results[1]
        print(f"[Quota] Kimi Usage: {current_usage}/{self.limit} (Last 2h)")

        return current_usage < self.limit

    async def record_usage(self):
        now = time.time()
        await self.redis.zadd(self.key, {str(now): now})
        await self.redis.expire(self.key, self.window_seconds + 60)
