import redis
import os
import json
import asyncio
from typing import Callable, Awaitable

class RedisMessenger:
    def __init__(self, host: str = "redis", port: int = 6379):
        self.redis_url = f"redis://{host}:{port}"
        self.client = redis.Redis.from_url(self.redis_url, decode_responses=True)
        self.pubsub = self.client.pubsub()

    def publish(self, channel: str, message: dict):
        """Publishes a JSON message to a specific channel."""
        try:
            payload = json.dumps(message)
            self.client.publish(channel, payload)
            print(f"[Redis] Published to {channel}: {payload[:50]}...")
        except Exception as e:
            print(f"[Redis] Error publishing: {e}")

    async def subscribe(self, channel: str, callback: Callable[[dict], Awaitable[None]]):
        """Subscribes to a channel and awaits the callback for each message."""
        pubsub = self.client.pubsub()
        await pubsub.subscribe(channel)
        print(f"[Redis] Subscribed to {channel}")

        # NOTE: This is a blocking loop in a real asyncio app;
        # usually run in a background task (asyncio.create_task).
        # We need to use redis-py's asyncio client for proper non-blocking behavior.
        # This implementation uses the sync client for simplicity in this snippet,
        # but for production V2, we should switch to `redis.asyncio`.
        pass

# Async Implementation for FastAPI
import redis.asyncio as aioredis

class AsyncMessenger:
    def __init__(self):
        self.host = os.getenv("REDIS_HOST", "redis")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        self.redis = aioredis.from_url(f"redis://{self.host}:{self.port}", decode_responses=True)

    async def publish(self, channel: str, message: dict):
        await self.redis.publish(channel, json.dumps(message))

    async def listen(self, channel: str):
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(channel)
        async for message in pubsub.listen():
            if message["type"] == "message":
                yield json.loads(message["data"])
