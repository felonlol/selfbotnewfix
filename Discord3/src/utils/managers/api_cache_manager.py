"""
API caching system with intelligent cache management and TTL.
"""
import asyncio
import json
import time
import hashlib
from typing import Any, Optional, Dict, List
from datetime import datetime, timedelta
from cachetools import TTLCache
from src.utils.styling import Style

class APICacheManager:
    """Advanced API caching with database persistence and intelligent management."""
    
    def __init__(self, database_manager=None, max_memory_cache=1000):
        self.db = database_manager
        
        # In-memory cache for frequently accessed data
        self.memory_cache = TTLCache(maxsize=max_memory_cache, ttl=300)  # 5 minutes
        
        # Cache configuration for different data types
        self.cache_configs = {
            "user_info": {"ttl": 3600, "priority": "high"},  # 1 hour
            "guild_info": {"ttl": 1800, "priority": "high"},  # 30 minutes
            "channel_info": {"ttl": 1800, "priority": "medium"},  # 30 minutes
            "member_info": {"ttl": 900, "priority": "medium"},  # 15 minutes
            "message_info": {"ttl": 300, "priority": "low"},  # 5 minutes
            "roblox_user": {"ttl": 7200, "priority": "high"},  # 2 hours
            "roblox_game": {"ttl": 3600, "priority": "medium"},  # 1 hour
            "api_response": {"ttl": 600, "priority": "low"}  # 10 minutes
        }
        
        # Cache statistics
        self.stats = {
            "hits": 0,
            "misses": 0,
            "memory_hits": 0,
            "db_hits": 0,
            "cache_size": 0,
            "last_cleanup": time.time()
        }
        
        # Automatic cleanup task
        self._cleanup_task = asyncio.create_task(self._periodic_cleanup())
        
        # Silent initialization - no status messages
    
    async def get(self, key: str, cache_type: str = "api_response") -> Optional[Any]:
        """
        Get cached data with intelligent fallback.
        
        Args:
            key: Cache key
            cache_type: Type of cached data for TTL management
            
        Returns:
            Cached data or None if not found/expired
        """
        # Check memory cache first
        memory_key = f"{cache_type}:{key}"
        if memory_key in self.memory_cache:
            self.stats["hits"] += 1
            self.stats["memory_hits"] += 1
            return self.memory_cache[memory_key]
        
        # Check database cache
        if self.db:
            cached_data = await self.db.get_cached_data(key, cache_type)
            if cached_data:
                self.stats["hits"] += 1
                self.stats["db_hits"] += 1
                
                # Store in memory cache for future access
                config = self.cache_configs.get(cache_type, self.cache_configs["api_response"])
                memory_ttl = min(config["ttl"], 300)  # Max 5 minutes in memory
                self.memory_cache[memory_key] = cached_data
                
                return cached_data
        
        self.stats["misses"] += 1
        return None
    
    async def set(self, key: str, data: Any, cache_type: str = "api_response", 
                  custom_ttl: Optional[int] = None) -> bool:
        """
        Cache data with intelligent storage strategy.
        
        Args:
            key: Cache key
            data: Data to cache
            cache_type: Type of data for TTL management
            custom_ttl: Override default TTL
            
        Returns:
            True if successfully cached
        """
        try:
            config = self.cache_configs.get(cache_type, self.cache_configs["api_response"])
            ttl = custom_ttl or config["ttl"]
            
            # Store in memory cache
            memory_key = f"{cache_type}:{key}"
            memory_ttl = min(ttl, 300)  # Max 5 minutes in memory
            self.memory_cache[memory_key] = data
            
            # Store in database cache for persistence
            if self.db:
                await self.db.cache_api_data(key, data, cache_type, ttl)
            
            self.stats["cache_size"] = len(self.memory_cache)
            return True
            
        except Exception as e:
            Style.print_error(f"Failed to cache data: {e}")
            return False
    
    async def invalidate(self, key: str, cache_type: str = None) -> bool:
        """
        Invalidate cached data.
        
        Args:
            key: Cache key to invalidate
            cache_type: Specific cache type or None for all types
            
        Returns:
            True if successfully invalidated
        """
        try:
            # Remove from memory cache
            if cache_type:
                memory_key = f"{cache_type}:{key}"
                self.memory_cache.pop(memory_key, None)
            else:
                # Remove all variants of this key
                keys_to_remove = [k for k in self.memory_cache.keys() if k.endswith(f":{key}")]
                for k in keys_to_remove:
                    self.memory_cache.pop(k, None)
            
            # Remove from database cache
            if self.db:
                await self.db.invalidate_cache(key, cache_type)
            
            return True
            
        except Exception as e:
            Style.print_error(f"Failed to invalidate cache: {e}")
            return False
    
    async def get_user_data(self, user_id: str, fetch_func=None) -> Optional[Dict]:
        """Smart caching for user data with automatic fetching."""
        cache_key = f"user_{user_id}"
        
        # Try cache first
        cached_data = await self.get(cache_key, "user_info")
        if cached_data:
            return cached_data
        
        # Fetch fresh data if function provided
        if fetch_func:
            try:
                fresh_data = await fetch_func(user_id)
                if fresh_data:
                    await self.set(cache_key, fresh_data, "user_info")
                    return fresh_data
            except Exception as e:
                Style.print_error(f"Failed to fetch user data: {e}")
        
        return None
    
    async def get_guild_data(self, guild_id: str, fetch_func=None) -> Optional[Dict]:
        """Smart caching for guild data with automatic fetching."""
        cache_key = f"guild_{guild_id}"
        
        cached_data = await self.get(cache_key, "guild_info")
        if cached_data:
            return cached_data
        
        if fetch_func:
            try:
                fresh_data = await fetch_func(guild_id)
                if fresh_data:
                    await self.set(cache_key, fresh_data, "guild_info")
                    return fresh_data
            except Exception as e:
                Style.print_error(f"Failed to fetch guild data: {e}")
        
        return None
    
    async def cache_api_response(self, endpoint: str, params: Dict, response_data: Any,
                               cache_type: str = "api_response") -> str:
        """
        Cache API response with automatic key generation.
        
        Args:
            endpoint: API endpoint
            params: Request parameters
            response_data: Response to cache
            cache_type: Type of cached data
            
        Returns:
            Generated cache key
        """
        # Generate deterministic cache key
        key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        cache_key = hashlib.md5(key_data.encode()).hexdigest()
        
        await self.set(cache_key, {
            "endpoint": endpoint,
            "params": params,
            "data": response_data,
            "cached_at": time.time()
        }, cache_type)
        
        return cache_key
    
    async def get_cached_api_response(self, endpoint: str, params: Dict, 
                                    cache_type: str = "api_response") -> Optional[Any]:
        """Get cached API response by endpoint and parameters."""
        key_data = f"{endpoint}:{json.dumps(params, sort_keys=True)}"
        cache_key = hashlib.md5(key_data.encode()).hexdigest()
        
        cached_response = await self.get(cache_key, cache_type)
        if cached_response:
            return cached_response.get("data")
        
        return None
    
    async def warm_cache(self, cache_targets: List[Dict]):
        """
        Warm up cache with frequently accessed data.
        
        Args:
            cache_targets: List of cache warming targets
                          [{"type": "user", "id": "123", "fetch_func": func}, ...]
        """
        Style.print_info(f"Warming cache with {len(cache_targets)} targets...")
        
        for target in cache_targets:
            try:
                target_type = target.get("type")
                target_id = target.get("id")
                fetch_func = target.get("fetch_func")
                
                if target_type == "user":
                    await self.get_user_data(target_id, fetch_func)
                elif target_type == "guild":
                    await self.get_guild_data(target_id, fetch_func)
                elif target_type == "custom":
                    # Custom cache warming
                    cache_key = target.get("key")
                    cache_type = target.get("cache_type", "api_response")
                    if fetch_func:
                        data = await fetch_func()
                        if data:
                            await self.set(cache_key, data, cache_type)
                
                # Small delay to avoid overwhelming
                await asyncio.sleep(0.1)
                
            except Exception as e:
                Style.print_error(f"Cache warming failed for target {target}: {e}")
        
        Style.print_success("Cache warming completed")
    
    async def get_cache_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics."""
        hit_rate = (self.stats["hits"] / (self.stats["hits"] + self.stats["misses"])) * 100 if (self.stats["hits"] + self.stats["misses"]) > 0 else 0
        
        stats = {
            "memory_cache": {
                "size": len(self.memory_cache),
                "max_size": self.memory_cache.maxsize,
                "usage_percent": (len(self.memory_cache) / self.memory_cache.maxsize) * 100
            },
            "performance": {
                "total_requests": self.stats["hits"] + self.stats["misses"],
                "cache_hits": self.stats["hits"],
                "cache_misses": self.stats["misses"],
                "hit_rate_percent": hit_rate,
                "memory_hits": self.stats["memory_hits"],
                "db_hits": self.stats["db_hits"]
            },
            "database_cache": {},
            "last_cleanup": datetime.fromtimestamp(self.stats["last_cleanup"]).isoformat()
        }
        
        # Get database cache stats if available
        if self.db:
            try:
                db_stats = await self.db.get_cache_stats()
                stats["database_cache"] = db_stats
            except Exception as e:
                stats["database_cache"] = {"error": str(e)}
        
        return stats
    
    async def cleanup_expired(self) -> int:
        """Clean up expired cache entries and return count of removed items."""
        removed_count = 0
        
        try:
            # Database cleanup
            if self.db:
                removed_count += await self.db.cleanup_expired_cache()
            
            # Memory cache automatically handles TTL expiration
            self.stats["last_cleanup"] = time.time()
            
            if removed_count > 0:
                Style.print_info(f"Cache cleanup: removed {removed_count} expired entries")
            
        except Exception as e:
            Style.print_error(f"Cache cleanup failed: {e}")
        
        return removed_count
    
    async def _periodic_cleanup(self):
        """Periodic cleanup task running in background."""
        while True:
            try:
                await asyncio.sleep(3600)  # Run every hour
                await self.cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception as e:
                Style.print_error(f"Periodic cleanup error: {e}")
    
    async def optimize_cache(self):
        """Optimize cache performance by analyzing access patterns."""
        try:
            # Analyze hit rates by cache type
            if self.db:
                access_patterns = await self.db.get_cache_access_patterns()
                
                for cache_type, pattern in access_patterns.items():
                    hit_rate = pattern.get("hit_rate", 0)
                    access_frequency = pattern.get("access_frequency", 0)
                    
                    # Adjust TTL based on patterns
                    if hit_rate > 0.8 and access_frequency > 100:
                        # High hit rate and frequent access - extend TTL
                        current_config = self.cache_configs.get(cache_type, {})
                        current_ttl = current_config.get("ttl", 600)
                        new_ttl = min(current_ttl * 1.2, 7200)  # Max 2 hours
                        
                        self.cache_configs[cache_type] = {
                            **current_config,
                            "ttl": int(new_ttl)
                        }
                        
                        Style.print_info(f"Optimized {cache_type} TTL to {new_ttl}s (high performance)")
                    
                    elif hit_rate < 0.3:
                        # Low hit rate - reduce TTL to save space
                        current_config = self.cache_configs.get(cache_type, {})
                        current_ttl = current_config.get("ttl", 600)
                        new_ttl = max(current_ttl * 0.8, 60)  # Min 1 minute
                        
                        self.cache_configs[cache_type] = {
                            **current_config,
                            "ttl": int(new_ttl)
                        }
                        
                        Style.print_info(f"Optimized {cache_type} TTL to {new_ttl}s (low performance)")
            
        except Exception as e:
            Style.print_error(f"Cache optimization failed: {e}")
    
    async def export_cache_data(self, cache_type: str = None) -> Dict[str, Any]:
        """Export cache data for backup or analysis."""
        exported_data = {
            "timestamp": datetime.now().isoformat(),
            "memory_cache": {},
            "database_cache": {},
            "config": self.cache_configs,
            "stats": self.stats
        }
        
        # Export memory cache
        for key, value in self.memory_cache.items():
            if cache_type is None or key.startswith(f"{cache_type}:"):
                exported_data["memory_cache"][key] = value
        
        # Export database cache
        if self.db:
            try:
                db_data = await self.db.export_cache_data(cache_type)
                exported_data["database_cache"] = db_data
            except Exception as e:
                exported_data["database_cache"] = {"error": str(e)}
        
        return exported_data
    
    async def clear_all_cache(self, cache_type: str = None):
        """Clear all cached data or specific cache type."""
        try:
            if cache_type:
                # Clear specific type from memory
                keys_to_remove = [k for k in self.memory_cache.keys() if k.startswith(f"{cache_type}:")]
                for key in keys_to_remove:
                    self.memory_cache.pop(key, None)
                
                # Clear from database
                if self.db:
                    await self.db.clear_cache_type(cache_type)
                
                Style.print_success(f"Cleared all {cache_type} cache data")
            else:
                # Clear everything
                self.memory_cache.clear()
                if self.db:
                    await self.db.clear_all_cache()
                
                Style.print_success("Cleared all cache data")
                
        except Exception as e:
            Style.print_error(f"Failed to clear cache: {e}")
    
    def __del__(self):
        """Cleanup on object destruction."""
        if hasattr(self, '_cleanup_task'):
            self._cleanup_task.cancel()
