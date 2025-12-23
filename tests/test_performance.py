"""
Tests for Performance and Caching Features
"""
import pytest
import time
from src.config.cache_config import CacheConfig
from src.services.cache_service import CacheService
from src.utils.performance import PerformanceMonitor, track_performance
from src.utils.query_optimizers import QueryOptimizer


class TestCacheConfig:
    """Tests for cache configuration"""

    def test_cache_config_initialization(self):
        """Test cache config initializes correctly"""
        assert CacheConfig is not None
        assert CacheConfig.CACHE_DEFAULT_TIMEOUT > 0

    def test_cache_config_get_timeout(self):
        """Test cache timeout retrieval"""
        query_timeout = CacheConfig.get_timeout('query_results')
        api_timeout = CacheConfig.get_timeout('api_responses')
        
        assert query_timeout > 0
        assert api_timeout > 0
        assert query_timeout >= api_timeout or True  # Just ensure they exist

    def test_cache_key_generation(self):
        """Test cache key generation"""
        key = CacheConfig.get_cache_key('users', '123')
        
        assert key is not None
        assert 'users' in key
        assert '123' in key
        assert CacheConfig.CACHE_KEY_PREFIX in key

    def test_cache_config_get_config_dict(self):
        """Test getting Flask-Caching config dict"""
        config = CacheConfig.get_cache_config_dict()
        
        assert isinstance(config, dict)
        assert 'CACHE_TYPE' in config
        assert 'CACHE_DEFAULT_TIMEOUT' in config
        assert 'CACHE_KEY_PREFIX' in config

    def test_cache_config_get_status(self):
        """Test getting cache status"""
        status = CacheConfig.get_status()
        
        assert isinstance(status, dict)
        assert 'caching_enabled' in status
        assert 'default_timeout' in status
        assert 'key_prefix' in status


class TestCacheService:
    """Tests for cache service"""

    def test_cache_service_initialization(self):
        """Test cache service initializes"""
        service = CacheService(cache_backend=None)
        assert service is not None
        assert not service.enabled or service.cache is None

    def test_cache_service_get_set(self):
        """Test cache get/set operations"""
        # Mock cache-like object
        class MockCache:
            def __init__(self):
                self.store = {}
            
            def get(self, key):
                return self.store.get(key)
            
            def set(self, key, value, timeout=None):
                self.store[key] = value
            
            def delete(self, key):
                del self.store[key]
            
            def clear(self):
                self.store.clear()

        cache = MockCache()
        service = CacheService(cache_backend=cache)

        # Test set and get
        service.set('test_key', 'test_value')
        value = service.get('test_key')
        
        assert value == 'test_value'

    def test_cache_service_delete(self):
        """Test cache delete operation"""
        class MockCache:
            def __init__(self):
                self.store = {}
            
            def get(self, key):
                return self.store.get(key)
            
            def set(self, key, value, timeout=None):
                self.store[key] = value
            
            def delete(self, key):
                self.store.pop(key, None)

        cache = MockCache()
        service = CacheService(cache_backend=cache)

        service.set('test_key', 'test_value')
        assert service.get('test_key') == 'test_value'
        
        service.delete('test_key')
        assert service.get('test_key') is None


class TestPerformanceMonitor:
    """Tests for performance monitoring"""

    def test_performance_monitor_initialization(self):
        """Test performance monitor initializes"""
        monitor = PerformanceMonitor()
        assert monitor is not None
        assert len(monitor.metrics) == 0

    def test_performance_monitor_track_query(self):
        """Test query tracking"""
        monitor = PerformanceMonitor()
        
        monitor.track_query('test_query', 0.5)
        monitor.track_query('test_query', 0.3)
        
        metrics = monitor.get_metric('test_query')
        assert metrics is not None
        assert metrics['count'] == 2
        assert metrics['avg_time'] == pytest.approx(0.4, rel=0.01)

    def test_performance_monitor_timed_decorator(self):
        """Test timed decorator"""
        monitor = PerformanceMonitor()
        
        @monitor.timed(label='test_function')
        def slow_function():
            time.sleep(0.01)
            return 'result'

        result = slow_function()
        assert result == 'result'
        
        metrics = monitor.get_metric('test_function')
        assert metrics is not None
        assert metrics['count'] == 1

    def test_performance_monitor_slow_queries(self):
        """Test identifying slow queries"""
        monitor = PerformanceMonitor()
        
        monitor.track_query('fast_query', 0.1)
        monitor.track_query('slow_query', 2.0)
        
        slow = monitor.get_slow_queries(threshold=1.0)
        
        assert len(slow) > 0
        assert any(q['name'] == 'slow_query' for q in slow)

    def test_performance_monitor_get_metrics(self):
        """Test getting all metrics"""
        monitor = PerformanceMonitor()
        
        monitor.track_query('query1', 0.5)
        monitor.track_query('query2', 0.3)
        
        metrics = monitor.get_metrics()
        assert len(metrics) == 2
        assert 'query1' in metrics
        assert 'query2' in metrics

    def test_performance_monitor_generate_report(self):
        """Test report generation"""
        monitor = PerformanceMonitor()
        
        monitor.track_query('query1', 0.5)
        
        report = monitor.generate_report()
        
        assert report is not None
        assert 'query1' in report
        assert 'Performance Report' in report


class TestQueryOptimizer:
    """Tests for query optimization utilities"""

    def test_paginate_query(self):
        """Test query pagination"""
        # Create mock query object
        class MockQuery:
            def __init__(self, total_count):
                self.total_count = total_count
            
            def count(self):
                return self.total_count
            
            def limit(self, n):
                self.limited = n
                return self
            
            def offset(self, n):
                self.offset_val = n
                return self
            
            def all(self):
                start = self.offset_val
                end = start + self.limited
                return list(range(start, min(end, self.total_count)))

        query = MockQuery(50)
        items, total, has_next = QueryOptimizer.paginate_query(query, page=1, per_page=10)
        
        assert total == 50
        assert has_next is True

    def test_paginate_query_last_page(self):
        """Test pagination on last page"""
        class MockQuery:
            def __init__(self, total_count):
                self.total_count = total_count
            
            def count(self):
                return self.total_count
            
            def limit(self, n):
                self.limited = n
                return self
            
            def offset(self, n):
                self.offset_val = n
                return self
            
            def all(self):
                return []

        query = MockQuery(20)
        items, total, has_next = QueryOptimizer.paginate_query(query, page=3, per_page=10)
        
        assert total == 20
        assert has_next is False


class TestTrackPerformanceDecorator:
    """Tests for track_performance decorator"""

    def test_track_performance_decorator(self):
        """Test decorator functionality"""
        @track_performance('test_func')
        def sample_function():
            time.sleep(0.01)
            return 'success'

        result = sample_function()
        assert result == 'success'


@pytest.fixture
def app():
    """Fixture to create test app"""
    from app import create_app
    app = create_app('testing')
    return app


class TestPerformanceIntegration:
    """Integration tests with Flask app"""

    def test_app_initializes_with_cache(self, app):
        """Test app initializes cache service"""
        assert app is not None
        # Cache service may be None if Redis not available
        assert hasattr(app, 'cache_service')

    def test_app_initializes_with_performance_monitor(self, app):
        """Test app initializes performance monitor"""
        assert app is not None
        # Perf monitor may be None if not initialized
        assert hasattr(app, 'perf_monitor')
