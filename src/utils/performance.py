"""
Performance Monitoring Module
Provides performance metrics and benchmarking utilities
"""
import logging
import time
import functools
from typing import Callable, Any, Optional
from datetime import datetime


logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Monitor and track performance metrics"""

    def __init__(self):
        """Initialize performance monitor"""
        self.metrics = {}
        self.query_times = []

    def track_query(self, query_name: str, execution_time: float):
        """
        Track query execution time

        Args:
            query_name: Name of the query
            execution_time: Execution time in seconds
        """
        if query_name not in self.metrics:
            self.metrics[query_name] = {
                'count': 0,
                'total_time': 0,
                'min_time': float('inf'),
                'max_time': 0,
                'avg_time': 0,
            }

        metric = self.metrics[query_name]
        metric['count'] += 1
        metric['total_time'] += execution_time
        metric['min_time'] = min(metric['min_time'], execution_time)
        metric['max_time'] = max(metric['max_time'], execution_time)
        metric['avg_time'] = metric['total_time'] / metric['count']

        if execution_time > 1.0:  # Log slow queries
            logger.warning(f"Slow query '{query_name}': {execution_time:.2f}s")

    def timed(self, label: str = None):
        """
        Decorator to measure function execution time

        Args:
            label: Label for the function

        Returns:
            Decorator function
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                func_label = label or func.__name__
                start_time = time.time()

                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    execution_time = time.time() - start_time
                    self.track_query(func_label, execution_time)
                    
                    if execution_time > 0.5:
                        logger.debug(
                            f"Performance: {func_label} took {execution_time:.3f}s"
                        )

            return wrapper
        return decorator

    def get_metrics(self) -> dict:
        """Get all collected metrics"""
        return self.metrics

    def get_metric(self, query_name: str) -> Optional[dict]:
        """
        Get metrics for specific query

        Args:
            query_name: Name of the query

        Returns:
            Metrics dictionary or None
        """
        return self.metrics.get(query_name)

    def get_slow_queries(self, threshold: float = 1.0) -> list:
        """
        Get slow queries above threshold

        Args:
            threshold: Time threshold in seconds

        Returns:
            List of slow queries
        """
        slow = []
        for name, metric in self.metrics.items():
            if metric['avg_time'] > threshold:
                slow.append({
                    'name': name,
                    'avg_time': metric['avg_time'],
                    'count': metric['count'],
                    'max_time': metric['max_time'],
                })
        return sorted(slow, key=lambda x: x['avg_time'], reverse=True)

    def clear_metrics(self):
        """Clear all metrics"""
        self.metrics = {}
        logger.info("Performance metrics cleared")

    def generate_report(self) -> str:
        """Generate performance report"""
        if not self.metrics:
            return "No metrics collected"

        report = "=== Performance Report ===\n"
        report += f"Generated: {datetime.now().isoformat()}\n\n"

        for name, metric in self.metrics.items():
            report += f"{name}:\n"
            report += f"  Count: {metric['count']}\n"
            report += f"  Avg: {metric['avg_time']:.3f}s\n"
            report += f"  Min: {metric['min_time']:.3f}s\n"
            report += f"  Max: {metric['max_time']:.3f}s\n"
            report += f"  Total: {metric['total_time']:.3f}s\n\n"

        return report


# Global performance monitor instance
_perf_monitor = PerformanceMonitor()


def get_performance_monitor() -> PerformanceMonitor:
    """Get global performance monitor instance"""
    return _perf_monitor


def track_performance(label: str = None):
    """
    Decorator to track function performance

    Args:
        label: Label for tracking

    Returns:
        Decorator function
    """
    monitor = get_performance_monitor()
    return monitor.timed(label=label)
