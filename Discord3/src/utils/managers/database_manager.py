"""
Database manager for persistent storage and caching.
"""
import aiosqlite
import json
import asyncio
import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from src.utils.styling import Style

class DatabaseManager:
    """Handles all database operations for the Discord bot."""
    
    def __init__(self, db_path: str = "data/bot_database.db"):
        self.db_path = db_path
        self.ensure_data_directory()
    
    def ensure_data_directory(self):
        """Ensure the data directory exists."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    async def initialize(self):
        """Initialize the database with required tables."""
        async with aiosqlite.connect(self.db_path) as db:
            # API Cache table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS api_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cache_key TEXT UNIQUE NOT NULL,
                    data TEXT NOT NULL,
                    expires_at DATETIME NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Rate limiting data
            await db.execute("""
                CREATE TABLE IF NOT EXISTS rate_limits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    endpoint TEXT NOT NULL,
                    last_request DATETIME NOT NULL,
                    request_count INTEGER DEFAULT 1,
                    delay_seconds REAL DEFAULT 0.0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User data cache
            await db.execute("""
                CREATE TABLE IF NOT EXISTS user_cache (
                    user_id TEXT PRIMARY KEY,
                    username TEXT,
                    data TEXT,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Chat history for AI
            await db.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    message TEXT NOT NULL,
                    response TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Bot statistics
            await db.execute("""
                CREATE TABLE IF NOT EXISTS bot_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command TEXT NOT NULL,
                    user_id TEXT,
                    execution_time REAL,
                    success BOOLEAN,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.commit()
            # Silent initialization - no status messages
    
    # API Cache Methods
    async def get_cached_data(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cached API data if not expired."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT data FROM api_cache 
                WHERE cache_key = ? AND expires_at > CURRENT_TIMESTAMP
            """, (cache_key,))
            result = await cursor.fetchone()
            
            if result:
                try:
                    return json.loads(result[0])
                except json.JSONDecodeError:
                    return None
            return None
    
    async def cache_data(self, cache_key: str, data: Dict[str, Any], ttl_seconds: int = 3600):
        """Cache API data with TTL."""
        expires_at = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO api_cache (cache_key, data, expires_at)
                VALUES (?, ?, ?)
            """, (cache_key, json.dumps(data), expires_at))
            await db.commit()
    
    async def cleanup_expired_cache(self):
        """Remove expired cache entries."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM api_cache WHERE expires_at <= CURRENT_TIMESTAMP")
            await db.commit()
    
    # Rate Limiting Methods
    async def get_rate_limit_data(self, endpoint: str) -> Dict[str, Any]:
        """Get rate limiting data for an endpoint."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT last_request, request_count, delay_seconds 
                FROM rate_limits WHERE endpoint = ?
                ORDER BY id DESC LIMIT 1
            """, (endpoint,))
            result = await cursor.fetchone()
            
            if result:
                return {
                    'last_request': datetime.fromisoformat(result[0]),
                    'request_count': result[1],
                    'delay_seconds': result[2]
                }
            return {'last_request': None, 'request_count': 0, 'delay_seconds': 0.0}
    
    async def update_rate_limit_data(self, endpoint: str, delay_seconds: float):
        """Update rate limiting data for an endpoint."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO rate_limits (endpoint, last_request, delay_seconds)
                VALUES (?, CURRENT_TIMESTAMP, ?)
            """, (endpoint, delay_seconds))
            await db.commit()
    
    # User Cache Methods
    async def cache_user_data(self, user_id: str, username: str, data: Dict[str, Any]):
        """Cache user data."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO user_cache (user_id, username, data, last_updated)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """, (user_id, username, json.dumps(data)))
            await db.commit()
    
    async def get_cached_user_data(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get cached user data."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT data FROM user_cache 
                WHERE user_id = ? AND last_updated > datetime('now', '-1 hour')
            """, (user_id,))
            result = await cursor.fetchone()
            
            if result:
                try:
                    return json.loads(result[0])
                except json.JSONDecodeError:
                    return None
            return None
    
    # Chat History Methods
    async def save_chat_interaction(self, user_id: str, message: str, response: str):
        """Save AI chat interaction."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO chat_history (user_id, message, response)
                VALUES (?, ?, ?)
            """, (user_id, message, response))
            await db.commit()
    
    async def get_chat_history(self, user_id: str, limit: int = 10) -> List[Dict[str, str]]:
        """Get recent chat history for context."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT message, response, timestamp FROM chat_history 
                WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?
            """, (user_id, limit))
            results = await cursor.fetchall()
            
            return [
                {
                    'message': row[0],
                    'response': row[1],
                    'timestamp': row[2]
                }
                for row in reversed(results)  # Reverse to get chronological order
            ]
    
    # Statistics Methods
    async def log_command_usage(self, command: str, user_id: str, execution_time: float, success: bool):
        """Log command usage statistics."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO bot_stats (command, user_id, execution_time, success)
                VALUES (?, ?, ?, ?)
            """, (command, user_id, execution_time, success))
            await db.commit()
    
    async def get_command_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get command usage statistics."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT 
                    command,
                    COUNT(*) as usage_count,
                    AVG(execution_time) as avg_time,
                    SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as success_count
                FROM bot_stats 
                WHERE timestamp > datetime('now', '-{} days')
                GROUP BY command
                ORDER BY usage_count DESC
            """.format(days))
            results = await cursor.fetchall()
            
            return {
                row[0]: {
                    'usage_count': row[1],
                    'avg_execution_time': row[2],
                    'success_rate': row[3] / row[1] if row[1] > 0 else 0
                }
                for row in results
            }
