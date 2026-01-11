"""
Cache Configuration Module
Manages Redis cache configuration and initialization
"""
import os
from typing import Optional


class CacheConfig:
    """Configuration for caching strategy"""

    # Redis Configuration
    REDIS_URL: str = os.getenv(
        'REDIS_URL',
        'redis://localhost:6379/0'
    )
    
    # Cache Settings
    CACHE_DEFAULT_TIMEOUT: int = int(os.getenv(
        'CACHE_DEFAULT_TIMEOUT',
        '300'
    ))
    
    CACHE_ENABLED: bool = os.getenv(
        'ENABLE_CACHING',
        'true'
    ).lower() == 'true'
    
    # Cache Timeouts by Type
    CACHE_TIMEOUTS = {
        'query_results': int(os.getenv('CACHE_TIMEOUT_QUERIES', '600')),
        'api_responses': int(os.getenv('CACHE_TIMEOUT_RESPONSES', '300')),
        'reports': int(os.getenv('CACHE_TIMEOUT_REPORTS', '3600')),
        'user_data': int(os.getenv('CACHE_TIMEOUT_USER', '1800')),
        'inventory': int(os.getenv('CACHE_TIMEOUT_INVENTORY', '600')),
    }

    # Cache Key Prefix
    CACHE_KEY_PREFIX: str = os.getenv(
        'CACHE_KEY_PREFIX',
        'almacen_pinfra:'
    )

    @classmethod
    def get_cache_config_dict(cls) -> dict:
        """Get Flask-Caching configuration dictionary"""
        return {
            'CACHE_TYPE': 'RedisCache' if cls.CACHE_ENABLED else 'SimpleCache',
            'CACHE_REDIS_URL': cls.REDIS_URL,
            'CACHE_DEFAULT_TIMEOUT': cls.CACHE_DEFAULT_TIMEOUT,
            'CACHE_KEY_PREFIX': cls.CACHE_KEY_PREFIX,
        }

    @classmethod
    def is_redis_available(cls) -> bool:
        """Check if Redis is configured and available"""
        if not cls.CACHE_ENABLED:
            return False
        
        try:
            import redis
            r = redis.from_url(cls.REDIS_URL, decode_responses=True)
            r.ping()
            return True
        except Exception:
            return False

    @classmethod
    def get_timeout(cls, cache_type: str) -> int:
        """Get cache timeout for specific type"""
        return cls.CACHE_TIMEOUTS.get(cache_type, cls.CACHE_DEFAULT_TIMEOUT)

    @classmethod
    def get_cache_key(cls, prefix: str, identifier: str) -> str:
        """Generate cache key with consistent format"""
        return f"{cls.CACHE_KEY_PREFIX}{prefix}:{identifier}"

    @classmethod
    def get_status(cls) -> dict:
        """Get current cache configuration status"""
        return {
            'caching_enabled': cls.CACHE_ENABLED,
            'default_timeout': cls.CACHE_DEFAULT_TIMEOUT,
            'redis_url': cls.REDIS_URL if cls.CACHE_ENABLED else 'disabled',
            'key_prefix': cls.CACHE_KEY_PREFIX,
            'redis_available': cls.is_redis_available(),
        }
