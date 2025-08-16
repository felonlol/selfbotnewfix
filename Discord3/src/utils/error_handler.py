"""
Enhanced error handling and recovery system.
"""
import asyncio
import traceback
import time
from typing import Callable, Any, Optional, Dict
from src.utils.styling import Style
from src.utils.logging_config import LoggerSetup
import logging

logger = logging.getLogger(__name__)

class ErrorHandler:
    """Advanced error handling with retry mechanisms and recovery strategies."""
    
    def __init__(self):
        self.retry_counts = {}
        self.circuit_breakers = {}
        self.error_stats = {}
    
    async def safe_execute(self, 
                          func: Callable, 
                          *args, 
                          max_retries: int = 3,
                          retry_delay: float = 1.0,
                          circuit_breaker_threshold: int = 5,
                          **kwargs) -> Optional[Any]:
        """Safely execute a function with comprehensive error handling."""
        func_name = func.__name__
        
        # Check circuit breaker
        if self._is_circuit_open(func_name, circuit_breaker_threshold):
            logger.warning(f"Circuit breaker open for {func_name}, skipping execution")
            return None
        
        for attempt in range(max_retries + 1):
            try:
                result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
                
                # Reset error count on success
                self.retry_counts[func_name] = 0
                self._record_success(func_name)
                
                return result
                
            except Exception as e:
                self._record_error(func_name, e)
                
                if attempt < max_retries:
                    delay = retry_delay * (2 ** attempt)  # Exponential backoff
                    logger.warning(f"Attempt {attempt + 1} failed for {func_name}: {e}. Retrying in {delay}s...")
                    Style.print_warning(f"⚠️ Retry {attempt + 1}/{max_retries} for {func_name} in {delay}s...")
                    await asyncio.sleep(delay)
                else:
                    logger.error(f"All {max_retries + 1} attempts failed for {func_name}: {e}")
                    Style.print_error(f"❌ All retries failed for {func_name}: {e}")
                    LoggerSetup.log_crash(e)
                    return None
    
    def _is_circuit_open(self, func_name: str, threshold: int) -> bool:
        """Check if circuit breaker is open for a function."""
        if func_name not in self.circuit_breakers:
            return False
        
        breaker = self.circuit_breakers[func_name]
        if breaker['failures'] >= threshold:
            time_since_last_failure = time.time() - breaker['last_failure']
            # Reset circuit breaker after 5 minutes
            if time_since_last_failure > 300:
                del self.circuit_breakers[func_name]
                return False
            return True
        return False
    
    def _record_error(self, func_name: str, error: Exception):
        """Record error for circuit breaker and statistics."""
        self.retry_counts[func_name] = self.retry_counts.get(func_name, 0) + 1
        
        if func_name not in self.circuit_breakers:
            self.circuit_breakers[func_name] = {'failures': 0, 'last_failure': 0}
        
        self.circuit_breakers[func_name]['failures'] += 1
        self.circuit_breakers[func_name]['last_failure'] = time.time()
        
        # Update error statistics
        error_type = type(error).__name__
        if func_name not in self.error_stats:
            self.error_stats[func_name] = {}
        self.error_stats[func_name][error_type] = self.error_stats[func_name].get(error_type, 0) + 1
    
    def _record_success(self, func_name: str):
        """Record successful execution."""
        if func_name in self.circuit_breakers:
            self.circuit_breakers[func_name]['failures'] = max(0, self.circuit_breakers[func_name]['failures'] - 1)
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get comprehensive error statistics."""
        return {
            "retry_counts": self.retry_counts,
            "circuit_breakers": self.circuit_breakers,
            "error_stats": self.error_stats
        }

# Global error handler instance
error_handler = ErrorHandler()
