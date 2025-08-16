"""
Smart rate limiting system with machine learning and predictive adjustments.
"""
import asyncio
import time
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict, deque
from src.utils.styling import Style

class SmartRateLimiter:
    """Advanced rate limiting with adaptive learning and prediction."""
    
    def __init__(self, database_manager=None):
        self.db = database_manager
        
        # Rate limit tracking
        self.request_history = defaultdict(deque)  # endpoint -> deque of timestamps
        self.rate_limit_events = defaultdict(list)  # endpoint -> list of rate limit events
        self.adaptive_delays = defaultdict(float)  # endpoint -> current adaptive delay
        
        # Learning parameters
        self.learning_window = 3600  # 1 hour learning window
        self.min_samples = 10  # Minimum samples for learning
        self.adjustment_factor = 0.1  # How much to adjust delays
        
        # Default rate limits by endpoint type
        self.default_limits = {
            "message_send": {"requests": 5, "window": 5},  # 5 requests per 5 seconds
            "message_delete": {"requests": 3, "window": 2},  # 3 deletes per 2 seconds
            "bulk_delete": {"requests": 1, "window": 3},  # 1 bulk per 3 seconds
            "user_fetch": {"requests": 10, "window": 10},  # 10 fetches per 10 seconds
            "channel_fetch": {"requests": 20, "window": 10},  # 20 fetches per 10 seconds
            "guild_fetch": {"requests": 5, "window": 10},  # 5 guild fetches per 10 seconds
            "default": {"requests": 5, "window": 5}  # Fallback
        }
        
        # Success rate tracking for optimization
        self.success_rates = defaultdict(lambda: {"total": 0, "successful": 0})
        
        # Silent initialization - no status messages
    
    async def wait_for_rate_limit(self, endpoint: str, priority: str = "normal") -> float:
        """
        Smart rate limiting with adaptive delays and priority handling.
        
        Args:
            endpoint: API endpoint or operation type
            priority: Request priority (low, normal, high, critical)
            
        Returns:
            Actual delay time applied
        """
        start_time = time.time()
        
        # Get or learn the optimal delay
        delay = await self._calculate_optimal_delay(endpoint, priority)
        
        if delay > 0:
            # Silent rate limiting - no status messages
            await asyncio.sleep(delay)
        
        # Record the request
        await self._record_request(endpoint, delay)
        
        actual_delay = time.time() - start_time
        return actual_delay
    
    async def _calculate_optimal_delay(self, endpoint: str, priority: str) -> float:
        """Calculate optimal delay based on learning and current conditions."""
        base_limit = self.default_limits.get(endpoint, self.default_limits["default"])
        
        # Get adaptive delay from learning
        adaptive_delay = self.adaptive_delays.get(endpoint, 0)
        
        # Calculate dynamic delay based on recent requests
        dynamic_delay = await self._calculate_dynamic_delay(endpoint, base_limit)
        
        # Apply priority modifiers
        priority_multiplier = self._get_priority_multiplier(priority)
        
        # Combine all factors
        total_delay = max(
            base_limit["window"] / base_limit["requests"],  # Base rate
            adaptive_delay,  # Learned optimal delay
            dynamic_delay  # Current traffic-based delay
        ) * priority_multiplier
        
        return max(0, total_delay)
    
    async def _calculate_dynamic_delay(self, endpoint: str, base_limit: Dict) -> float:
        """Calculate delay based on recent request patterns."""
        now = time.time()
        window = base_limit["window"]
        max_requests = base_limit["requests"]
        
        # Clean old requests
        history = self.request_history[endpoint]
        while history and now - history[0] > window:
            history.popleft()
        
        # Calculate current request rate
        current_requests = len(history)
        
        if current_requests >= max_requests:
            # At rate limit, calculate delay to next available slot
            oldest_request = history[0] if history else now
            delay_needed = window - (now - oldest_request)
            return max(0, delay_needed + 0.1)  # Add small buffer
        
        return 0
    
    def _get_priority_multiplier(self, priority: str) -> float:
        """Get delay multiplier based on priority."""
        multipliers = {
            "critical": 0.5,  # Critical requests get faster processing
            "high": 0.7,
            "normal": 1.0,
            "low": 1.5  # Low priority requests wait longer
        }
        return multipliers.get(priority, 1.0)
    
    async def _record_request(self, endpoint: str, delay: float):
        """Record a request for learning purposes."""
        now = time.time()
        
        # Add to request history
        self.request_history[endpoint].append(now)
        
        # Persist to database if available
        if self.db:
            # Ensure delay is a float, not a dict
            delay_value = float(delay) if delay is not None else 0.0
            await self.db.update_rate_limit_data(endpoint, delay_value)
    
    async def record_rate_limit_hit(self, endpoint: str, retry_after: float):
        """Record when we hit a rate limit for learning."""
        event = {
            "timestamp": time.time(),
            "retry_after": retry_after,
            "adaptive_delay": self.adaptive_delays.get(endpoint, 0)
        }
        
        self.rate_limit_events[endpoint].append(event)
        
        # Learn from this event
        await self._learn_from_rate_limit(endpoint, event)
        
        Style.print_warning(f"Rate limit hit for {endpoint}. Learning new pattern...")
    
    async def _learn_from_rate_limit(self, endpoint: str, event: Dict):
        """Learn and adjust delays based on rate limit events."""
        current_delay = self.adaptive_delays.get(endpoint, 0)
        retry_after = event["retry_after"]
        
        # Increase adaptive delay based on rate limit
        new_delay = max(current_delay * 1.2, retry_after * 0.5)
        self.adaptive_delays[endpoint] = min(new_delay, 30.0)  # Cap at 30 seconds
        
        Style.print_info(f"Adaptive delay for {endpoint} adjusted to {new_delay:.2f}s")
        
        # Persist learning
        if self.db:
            await self.db.update_rate_limit_data(endpoint, new_delay)
    
    async def record_success(self, endpoint: str, success: bool):
        """Record request success for optimization."""
        stats = self.success_rates[endpoint]
        stats["total"] += 1
        if success:
            stats["successful"] += 1
        
        # Adjust delays based on success rate
        if stats["total"] >= self.min_samples:
            success_rate = stats["successful"] / stats["total"]
            await self._optimize_for_success_rate(endpoint, success_rate)
    
    async def _optimize_for_success_rate(self, endpoint: str, success_rate: float):
        """Optimize delays based on success rate."""
        current_delay = self.adaptive_delays.get(endpoint, 0)
        
        if success_rate >= 0.95:  # Very high success rate
            # Can afford to be more aggressive
            new_delay = current_delay * 0.95
        elif success_rate >= 0.85:  # Good success rate
            # Maintain current delay
            new_delay = current_delay
        elif success_rate >= 0.70:  # Moderate success rate
            # Be more conservative
            new_delay = current_delay * 1.1
        else:  # Low success rate
            # Be much more conservative
            new_delay = current_delay * 1.3
        
        self.adaptive_delays[endpoint] = max(0, min(new_delay, 30.0))
        
        if abs(new_delay - current_delay) > 0.1:
            Style.print_info(f"Optimized {endpoint} delay: {new_delay:.2f}s (success rate: {success_rate:.1%})")
    
    async def get_rate_limit_stats(self) -> Dict[str, Any]:
        """Get comprehensive rate limiting statistics."""
        stats = {
            "endpoints": {},
            "global_stats": {
                "total_endpoints": len(self.adaptive_delays),
                "avg_adaptive_delay": sum(self.adaptive_delays.values()) / len(self.adaptive_delays) if self.adaptive_delays else 0
            }
        }
        
        for endpoint in set(list(self.adaptive_delays.keys()) + list(self.success_rates.keys())):
            endpoint_stats = {
                "adaptive_delay": self.adaptive_delays.get(endpoint, 0),
                "recent_requests": len(self.request_history[endpoint]),
                "rate_limit_events": len(self.rate_limit_events[endpoint]),
                "success_rate": 0
            }
            
            # Calculate success rate
            if endpoint in self.success_rates:
                sr = self.success_rates[endpoint]
                if sr["total"] > 0:
                    endpoint_stats["success_rate"] = sr["successful"] / sr["total"]
            
            stats["endpoints"][endpoint] = endpoint_stats
        
        return stats
    
    async def reset_learning(self, endpoint: str = None):
        """Reset learning data for an endpoint or all endpoints."""
        if endpoint:
            self.adaptive_delays.pop(endpoint, None)
            self.rate_limit_events[endpoint].clear()
            self.success_rates.pop(endpoint, None)
            self.request_history[endpoint].clear()
            Style.print_success(f"Reset learning data for {endpoint}")
        else:
            self.adaptive_delays.clear()
            self.rate_limit_events.clear()
            self.success_rates.clear()
            self.request_history.clear()
            Style.print_success("Reset all learning data")
    
    async def predict_optimal_timing(self, endpoint: str, request_count: int) -> Dict[str, Any]:
        """Predict optimal timing for a batch of requests."""
        current_delay = self.adaptive_delays.get(endpoint, 0)
        base_limit = self.default_limits.get(endpoint, self.default_limits["default"])
        
        # Calculate timing based on current rate limits
        requests_per_window = base_limit["requests"]
        window_size = base_limit["window"]
        
        # Add adaptive delays
        effective_delay = max(window_size / requests_per_window, current_delay)
        
        # Calculate batch timing
        total_time = request_count * effective_delay
        parallel_windows = max(1, request_count // requests_per_window)
        parallel_time = parallel_windows * window_size
        
        return {
            "sequential_time": total_time,
            "parallel_time": parallel_time,
            "recommended_delay": effective_delay,
            "batches_needed": parallel_windows,
            "requests_per_batch": requests_per_window,
            "estimated_completion": datetime.now() + timedelta(seconds=min(total_time, parallel_time))
        }
    
    async def create_burst_allowance(self, endpoint: str, burst_size: int, duration: float):
        """Create temporary burst allowance for critical operations."""
        original_delay = self.adaptive_delays.get(endpoint, 0)
        
        # Temporarily reduce delay for burst
        burst_delay = original_delay * 0.3  # 70% reduction
        self.adaptive_delays[endpoint] = burst_delay
        
        Style.print_warning(f"Burst mode activated for {endpoint}: {burst_size} requests over {duration}s")
        
        # Schedule restoration
        asyncio.create_task(self._restore_after_burst(endpoint, original_delay, duration))
    
    async def _restore_after_burst(self, endpoint: str, original_delay: float, duration: float):
        """Restore normal delays after burst period."""
        await asyncio.sleep(duration)
        self.adaptive_delays[endpoint] = original_delay * 1.5  # Conservative after burst
        Style.print_info(f"Burst mode ended for {endpoint}. Conservative delays restored.")
        
        # Gradually return to normal
        await asyncio.sleep(60)  # Wait 1 minute
        self.adaptive_delays[endpoint] = original_delay
        Style.print_info(f"Normal delays restored for {endpoint}")
