import time
from abc import ABC, abstractmethod
import redis.asyncio as redis
from app.core.config import settings

class RateLimitService(ABC):
    @abstractmethod
    async def is_allowed(self, client_id: str) -> tuple[bool, int]:
        """Returns (is_allowed, retry_after)"""
        pass

class FixedWindowRedis(RateLimitService):
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client

    async def is_allowed(self, client_id: str) -> tuple[bool, int]:
        key = f"rl:fixed:{client_id}"
        
        # INCR returns the value after incrementing
        count = await self.redis.incr(key)
        
        if count == 1:
            # First request in this window, set expiration
            await self.redis.expire(key, settings.RATE_LIMIT_WINDOW)
            
        if count > settings.RATE_LIMIT_REQUESTS:
            ttl = await self.redis.ttl(key)
            return False, max(0, ttl)
            
        return True, 0

class SlidingWindowRedis(RateLimitService):
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client

    async def is_allowed(self, client_id: str) -> tuple[bool, int]:
        key = f"rl:sliding:{client_id}"
        now = time.time()
        window_start = now - settings.RATE_LIMIT_WINDOW
        
        # Use Lua script for atomicity
        lua_script = """
        local key = KEYS[1]
        local now = tonumber(ARGV[1])
        local window_start = tonumber(ARGV[2])
        local limit = tonumber(ARGV[3])
        local window_size = tonumber(ARGV[4])

        -- Remove old entries
        redis.call('ZREMRANGEBYSCORE', key, 0, window_start)
        
        -- Get current count
        local current_count = redis.call('ZCARD', key)
        
        if current_count < limit then
            -- Add new request
            redis.call('ZADD', key, now, now)
            -- Refresh expiration
            redis.call('EXPIRE', key, window_size)
            return {1, 0}
        else
            -- Get how long until the oldest entry slides out
            local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
            local retry_after = 0
            if oldest[2] then
                retry_after = math.ceil(tonumber(oldest[2]) - window_start)
            end
            return {0, retry_after}
        end
        """
        
        result = await self.redis.eval(lua_script, 1, key, now, window_start, settings.RATE_LIMIT_REQUESTS, settings.RATE_LIMIT_WINDOW)
        
        return bool(result[0]), result[1]

def get_rate_limiter() -> RateLimitService:
    redis_client = redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, decode_responses=True)
    if settings.RATE_LIMIT_ALGORITHM == "sliding":
        return SlidingWindowRedis(redis_client)
    return FixedWindowRedis(redis_client)
