"""
Redis cache service for storing analysis results and rate limiting
"""
import json
import logging
from typing import Any, Optional
from datetime import timedelta

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

from app.config import settings

logger = logging.getLogger(__name__)


class CacheService:
    """Redis cache service with fallback to in-memory cache"""
    
    def __init__(self):
        self.redis_client: Optional[Any] = None
        self.memory_cache: dict = {}
        self.use_redis = settings.REDIS_URL and REDIS_AVAILABLE
        
        if self.use_redis:
            try:
                self.redis_client = redis.from_url(
                    settings.REDIS_URL,
                    encoding="utf-8",
                    decode_responses=True
                )
                logger.info("Redis cache initialized")
            except Exception as e:
                logger.warning(f"Failed to connect to Redis, using in-memory cache: {e}")
                self.use_redis = False
        else:
            logger.info("Using in-memory cache (Redis not available)")
    
    async def get(self, key: str) -> Optional[str]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        try:
            if self.use_redis and self.redis_client:
                value = await self.redis_client.get(key)
                return value
            else:
                return self.memory_cache.get(key)
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            return None
    
    async def set(
        self,
        key: str,
        value: str,
        expire: Optional[int] = None
    ) -> bool:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            expire: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.use_redis and self.redis_client:
                if expire:
                    await self.redis_client.setex(key, expire, value)
                else:
                    await self.redis_client.set(key, value)
                return True
            else:
                self.memory_cache[key] = value
                # Note: In-memory cache doesn't support expiration
                return True
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete value from cache
        
        Args:
            key: Cache key
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.use_redis and self.redis_client:
                await self.redis_client.delete(key)
                return True
            else:
                self.memory_cache.pop(key, None)
                return True
        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False
    
    async def get_json(self, key: str) -> Optional[dict]:
        """
        Get JSON value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Parsed JSON dict or None if not found
        """
        value = await self.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON from cache key {key}: {e}")
                return None
        return None
    
    async def set_json(
        self,
        key: str,
        value: dict,
        expire: Optional[int] = None
    ) -> bool:
        """
        Set JSON value in cache
        
        Args:
            key: Cache key
            value: Dict to cache as JSON
            expire: Expiration time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            json_str = json.dumps(value)
            return await self.set(key, json_str, expire)
        except (TypeError, ValueError) as e:
            logger.error(f"Failed to serialize JSON for cache key {key}: {e}")
            return False
    
    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment a counter in cache
        
        Args:
            key: Cache key
            amount: Amount to increment by
            
        Returns:
            New value after increment, or None on error
        """
        try:
            if self.use_redis and self.redis_client:
                return await self.redis_client.incrby(key, amount)
            else:
                current = int(self.memory_cache.get(key, 0))
                new_value = current + amount
                self.memory_cache[key] = str(new_value)
                return new_value
        except Exception as e:
            logger.error(f"Cache increment error for key {key}: {e}")
            return None
    
    async def rate_limit_check(
        self,
        identifier: str,
        max_requests: int,
        window_seconds: int
    ) -> tuple[bool, int]:
        """
        Check if rate limit is exceeded
        
        Args:
            identifier: Unique identifier (e.g., IP address, user ID)
            max_requests: Maximum number of requests allowed
            window_seconds: Time window in seconds
            
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        key = f"rate_limit:{identifier}"
        
        try:
            current = await self.increment(key)
            
            if current == 1:
                # First request in window, set expiration
                if self.use_redis and self.redis_client:
                    await self.redis_client.expire(key, window_seconds)
            
            if current and current <= max_requests:
                return True, max_requests - current
            else:
                return False, 0
                
        except Exception as e:
            logger.error(f"Rate limit check error for {identifier}: {e}")
            # On error, allow the request
            return True, max_requests
    
    async def cache_pr_analysis(
        self,
        pr_number: int,
        repository: str,
        analysis_data: dict,
        expire_hours: int = 24
    ) -> bool:
        """
        Cache PR analysis results
        
        Args:
            pr_number: Pull request number
            repository: Repository name
            analysis_data: Analysis data to cache
            expire_hours: Cache expiration in hours
            
        Returns:
            True if successful, False otherwise
        """
        key = f"pr_analysis:{repository}:{pr_number}"
        expire_seconds = expire_hours * 3600
        return await self.set_json(key, analysis_data, expire_seconds)
    
    async def get_cached_pr_analysis(
        self,
        pr_number: int,
        repository: str
    ) -> Optional[dict]:
        """
        Get cached PR analysis results
        
        Args:
            pr_number: Pull request number
            repository: Repository name
            
        Returns:
            Cached analysis data or None if not found
        """
        key = f"pr_analysis:{repository}:{pr_number}"
        return await self.get_json(key)
    
    async def close(self):
        """Close Redis connection"""
        if self.use_redis and self.redis_client:
            await self.redis_client.close()
            logger.info("Redis connection closed")


# Global cache service instance
_cache_service: Optional[CacheService] = None


def get_cache_service() -> CacheService:
    """Get or create cache service instance"""
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
    return _cache_service


# Made with Bob