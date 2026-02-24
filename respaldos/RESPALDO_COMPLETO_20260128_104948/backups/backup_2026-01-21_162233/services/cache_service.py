"""
Cache Service Module
Provides high-level caching operations
"""
import logging
from typing import Optional, Any, Callable
from functools import wraps
import json
from src.config.cache_config import CacheConfig


logger = logging.getLogger(__name__)


class CacheService:
    """Service for managing cache operations"""

    def __init__(self, cache_backend=None):
        """Initialize cache service with optional backend"""
        self.cache = cache_backend
        self.enabled = CacheConfig.CACHE_ENABLED

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get value from cache

        Args:
            key: Cache key
            default: Default value if not found

        Returns:
            Cached value or default
        """
        if not self.enabled or not self.cache:
            return default

        try:
            value = self.cache.get(key)
            if value is not None:
                logger.debug(f"Cache hit: {key}")
                return value
            logger.debug(f"Cache miss: {key}")
            return default
        except Exception as e:
            logger.warning(f"Cache get failed for {key}: {str(e)}")
            return default

    def set(
        self,
        key: str,
        value: Any,
        timeout: Optional[int] = None,
        cache_type: str = 'query_results'
    ) -> bool:
        """
        Set value in cache

        Args:
            key: Cache key
            value: Value to cache
            timeout: Cache timeout (uses default if None)
            cache_type: Type of cache for default timeout

        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.cache:
            return False

        timeout = timeout or CacheConfig.get_timeout(cache_type)

        try:
            self.cache.set(key, value, timeout=timeout)
            logger.debug(f"Cache set: {key} (timeout: {timeout}s)")
            return True
        except Exception as e:
            logger.warning(f"Cache set failed for {key}: {str(e)}")
            return False

    def delete(self, key: str) -> bool:
        """
        Delete key from cache

        Args:
            key: Cache key to delete

        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.cache:
            return False

        try:
            self.cache.delete(key)
            logger.debug(f"Cache deleted: {key}")
            return True
        except Exception as e:
            logger.warning(f"Cache delete failed for {key}: {str(e)}")
            return False

    def clear(self) -> bool:
        """
        Clear all cache

        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.cache:
            return False

        try:
            self.cache.clear()
            logger.info("Cache cleared")
            return True
        except Exception as e:
            logger.warning(f"Cache clear failed: {str(e)}")
            return False

    def cached(
        self,
        timeout: Optional[int] = None,
        cache_type: str = 'query_results',
        key_prefix: str = ''
    ):
        """
        Decorator for caching function results

        Args:
            timeout: Cache timeout
            cache_type: Type of cache
            key_prefix: Prefix for cache key

        Returns:
            Decorator function
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Generate cache key
                cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args) + str(kwargs))}"
                cache_key = CacheConfig.get_cache_key(key_prefix or func.__name__, str(hash(str(args) + str(kwargs))))

                # Try to get from cache
                cached_value = self.get(cache_key)
                if cached_value is not None:
                    return cached_value

                # Execute function and cache result
                result = func(*args, **kwargs)
                self.set(cache_key, result, timeout=timeout, cache_type=cache_type)

                return result
            return wrapper
        return decorator

    def get_stats(self) -> dict:
        """Get cache statistics"""
        if not self.enabled or not self.cache:
            return {'enabled': False}

        try:
            # Try to get Redis info if available
            if hasattr(self.cache, 'connection_pool'):
                stats = self.cache.info()
                return {
                    'enabled': True,
                    'type': 'Redis',
                    'connected_clients': stats.get('connected_clients', 0),
                    'used_memory': stats.get('used_memory_human', 'N/A'),
                    'keyspace_hits': stats.get('keyspace_hits', 0),
                    'keyspace_misses': stats.get('keyspace_misses', 0),
                }
            return {'enabled': True, 'type': 'SimpleCache'}
        except Exception as e:
            logger.warning(f"Failed to get cache stats: {str(e)}")
            return {'enabled': True, 'error': str(e)}


def init_cache_service(app, cache_backend=None) -> CacheService:
    """
    Initialize cache service with Flask app

    Args:
        app: Flask application
        cache_backend: Cache backend (uses Flask-Caching default if None)

    Returns:
        CacheService instance
    """
    if cache_backend is None:
        from flask_caching import Cache
        cache_backend = Cache(app, config=CacheConfig.get_cache_config_dict())

    service = CacheService(cache_backend)
    
    if CacheConfig.CACHE_ENABLED:
        redis_ok = CacheConfig.is_redis_available()
        status = "Redis" if redis_ok else "SimpleCache"
        logger.info(f"[OK] Cache service initialized ({status})")
    else:
        logger.info("⚠ Caching disabled")

    return service


_cache_service_instance = None


def get_cache_service():
    """
    Get the current cache service instance
    
    Returns:
        CacheService instance or None
    """
    global _cache_service_instance
    return _cache_service_instance


def set_cache_service(service):
    """
    Set the global cache service instance
    
    Args:
        service: CacheService instance
    """
    global _cache_service_instance
    _cache_service_instance = service
