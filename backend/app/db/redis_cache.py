"""
Redis cache connection and utilities.
"""
import redis.asyncio as redis
from typing import Optional, Any
import json
from app.core.config import settings


class RedisCache:
    """Redis cache manager for real-time metrics."""
    
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
    
    async def connect(self):
        """Initialize Redis connection."""
        self.redis = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def disconnect(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self.redis:
            return None
        value = await self.redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: int = settings.CACHE_TTL
    ):
        """Set value in cache with TTL."""
        if not self.redis:
            return
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await self.redis.setex(key, ttl, value)
    
    async def delete(self, key: str):
        """Delete key from cache."""
        if self.redis:
            await self.redis.delete(key)
    
    async def lpush(self, key: str, value: Any):
        """Push to list (for time-series data)."""
        if self.redis:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            await self.redis.lpush(key, value)
    
    async def lrange(self, key: str, start: int = 0, end: int = -1) -> list:
        """Get range from list."""
        if not self.redis:
            return []
        values = await self.redis.lrange(key, start, end)
        result = []
        for v in values:
            try:
                result.append(json.loads(v))
            except json.JSONDecodeError:
                result.append(v)
        return result
    
    async def ltrim(self, key: str, start: int, end: int):
        """Trim list to specified range."""
        if self.redis:
            await self.redis.ltrim(key, start, end)


# Global cache instance
cache = RedisCache()


async def get_cache() -> RedisCache:
    """Dependency to get cache instance."""
    return cache
