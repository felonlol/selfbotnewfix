"""
Advanced Anti-Ban Protection System
"""
import random
import time
import asyncio
import json
import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

class AntiBanManager:
    """Manages advanced anti-ban features and behavior patterns."""
    
    def __init__(self):
        self.session_data = {
            "start_time": time.time(),
            "request_count": 0,
            "last_activity": time.time(),
            "activity_pattern": [],
            "rate_limit_hits": 0,
            "suspicion_level": 0
        }
        
        # Behavioral patterns
        self.human_patterns = {
            "typing_speeds": (50, 200),  # Characters per minute range
            "pause_probability": 0.15,   # Chance to pause while "typing"
            "reaction_times": (1.2, 4.5), # Seconds to react to messages
            "activity_breaks": (300, 1800) # Break duration range (5-30 minutes)
        }
        
        # Rate limiting awareness
        self.rate_limits = {
            "messages": {"limit": 5, "window": 5, "requests": []},
            "reactions": {"limit": 1, "window": 0.25, "requests": []},
            "channel_changes": {"limit": 10, "window": 10, "requests": []},
            "user_lookups": {"limit": 3, "window": 1, "requests": []}
        }
        
        self.ban_indicators = []
        
    def should_take_break(self) -> bool:
        """Determine if the bot should take a human-like break."""
        current_time = time.time()
        session_duration = current_time - self.session_data["start_time"]
        
        # Force break conditions
        if session_duration > 7200:  # 2 hours continuous use
            return True
        if self.session_data["request_count"] > 500:  # Too many requests
            return True
        if self.session_data["suspicion_level"] > 7:  # High suspicion
            return True
            
        # Random break probability (increases with session time)
        break_probability = min(0.1 + (session_duration / 3600) * 0.05, 0.3)
        return random.random() < break_probability
    
    def get_break_duration(self) -> float:
        """Get realistic break duration."""
        if self.session_data["suspicion_level"] > 5:
            # Longer breaks when suspicious
            return random.uniform(600, 2400)  # 10-40 minutes
        elif self.session_data["request_count"] > 300:
            # Medium breaks for high activity
            return random.uniform(180, 900)   # 3-15 minutes
        else:
            # Normal short breaks
            return random.uniform(60, 300)    # 1-5 minutes
    
    def simulate_human_typing_delay(self, message_length: int) -> float:
        """Calculate realistic typing delay based on message length."""
        words = message_length / 5  # Average word length
        base_time = words / random.uniform(40, 80)  # 40-80 WPM typing speed
        
        # Add thinking pauses
        thinking_time = random.uniform(0.5, 2.0) if random.random() < 0.3 else 0
        
        # Add random typo corrections (brief pauses)
        typo_corrections = random.randint(0, max(1, len(str(message_length)) // 20))
        correction_time = typo_corrections * random.uniform(0.2, 0.8)
        
        total_time = base_time + thinking_time + correction_time
        return max(1.0, total_time)  # Minimum 1 second
    
    def check_rate_limit(self, action_type: str) -> Tuple[bool, float]:
        """Check if action would hit rate limit and return wait time if needed."""
        current_time = time.time()
        
        if action_type not in self.rate_limits:
            return True, 0.0
        
        rate_config = self.rate_limits[action_type]
        requests = rate_config["requests"]
        
        # Clean old requests outside the window
        cutoff_time = current_time - rate_config["window"]
        rate_config["requests"] = [req_time for req_time in requests if req_time > cutoff_time]
        
        # Check if we're at the limit
        if len(rate_config["requests"]) >= rate_config["limit"]:
            # Calculate wait time until oldest request expires
            oldest_request = min(rate_config["requests"])
            wait_time = rate_config["window"] - (current_time - oldest_request)
            return False, max(0, wait_time + random.uniform(0.1, 0.5))  # Add small buffer
        
        # Record this request
        rate_config["requests"].append(current_time)
        return True, 0.0
    
    def get_smart_delay(self, action_type: str, context: Dict = None) -> float:
        """Get intelligent delay based on action type and context."""
        base_delays = {
            "message": (0.8, 3.2),
            "reaction": (0.3, 1.5),
            "channel_change": (1.0, 4.0),
            "user_lookup": (0.5, 2.0),
            "command": (1.2, 3.8),
            "typing_start": (0.2, 0.8),
            "typing_stop": (0.1, 0.4)
        }
        
        min_delay, max_delay = base_delays.get(action_type, (0.5, 2.0))
        
        # Adjust based on time of day (humans are slower at night)
        current_hour = datetime.now().hour
        if 23 <= current_hour or current_hour <= 6:  # Night hours
            min_delay *= 1.5
            max_delay *= 2.0
        elif 12 <= current_hour <= 14:  # Lunch time (faster)
            min_delay *= 0.8
            max_delay *= 0.9
        
        # Adjust based on recent activity (fatigue)
        recent_activity = len([t for t in self.session_data["activity_pattern"] 
                              if time.time() - t < 300])  # Last 5 minutes
        if recent_activity > 20:  # High activity
            min_delay *= 1.3
            max_delay *= 1.6
        
        return random.uniform(min_delay, max_delay)
    
    def simulate_reading_time(self, content_length: int) -> float:
        """Simulate time needed to read content before responding."""
        if content_length == 0:
            return 0.0
        
        # Average reading speed: 200-300 words per minute
        words = content_length / 5  # Estimate words from character count
        reading_speed = random.uniform(200, 300)  # WPM
        
        base_reading_time = (words / reading_speed) * 60  # Convert to seconds
        
        # Add comprehension time for complex content
        if content_length > 200:
            comprehension_time = random.uniform(0.5, 2.0)
        else:
            comprehension_time = random.uniform(0.1, 0.5)
        
        return max(0.5, base_reading_time + comprehension_time)
    
    def log_suspicious_activity(self, activity: str, severity: int = 1):
        """Log potentially suspicious activity."""
        self.ban_indicators.append({
            "timestamp": time.time(),
            "activity": activity,
            "severity": severity
        })
        
        self.session_data["suspicion_level"] += severity
        
        # Clean old indicators (older than 1 hour)
        cutoff_time = time.time() - 3600
        self.ban_indicators = [
            indicator for indicator in self.ban_indicators 
            if indicator["timestamp"] > cutoff_time
        ]
    
    def get_natural_activity_schedule(self) -> Dict[str, float]:
        """Generate natural-looking activity schedule."""
        current_hour = datetime.now().hour
        
        # Activity levels by hour (0.0 to 1.0)
        activity_schedule = {
            # Night hours (low activity)
            0: 0.1, 1: 0.05, 2: 0.05, 3: 0.05, 4: 0.05, 5: 0.1,
            # Morning (gradually increasing)
            6: 0.2, 7: 0.4, 8: 0.6, 9: 0.8,
            # Day hours (high activity)
            10: 0.9, 11: 0.95, 12: 0.8, 13: 0.7, 14: 0.9,
            15: 0.95, 16: 0.9, 17: 0.8,
            # Evening (moderate to low)
            18: 0.7, 19: 0.6, 20: 0.5, 21: 0.4, 22: 0.3, 23: 0.2
        }
        
        return {
            "current_activity_level": activity_schedule.get(current_hour, 0.5),
            "should_be_active": activity_schedule.get(current_hour, 0.5) > 0.3,
            "peak_hours": current_hour in [10, 11, 14, 15, 16]
        }
    
    def should_simulate_afk(self) -> bool:
        """Determine if bot should simulate being AFK."""
        schedule = self.get_natural_activity_schedule()
        
        # Higher chance to be AFK during low activity hours
        afk_probability = 1.0 - schedule["current_activity_level"]
        
        # Increase AFK chance if we've been active for a while
        active_duration = time.time() - self.session_data["last_activity"]
        if active_duration > 3600:  # Active for over an hour
            afk_probability += 0.3
        
        return random.random() < afk_probability
    
    def get_comprehensive_stats(self) -> Dict:
        """Get comprehensive anti-ban statistics."""
        current_time = time.time()
        session_duration = current_time - self.session_data["start_time"]
        
        return {
            "session_duration_minutes": session_duration / 60,
            "total_requests": self.session_data["request_count"],
            "requests_per_minute": self.session_data["request_count"] / max(1, session_duration / 60),
            "suspicion_level": self.session_data["suspicion_level"],
            "rate_limit_hits": self.session_data["rate_limit_hits"],
            "recent_ban_indicators": len(self.ban_indicators),
            "current_activity_level": self.get_natural_activity_schedule()["current_activity_level"],
            "recommendation": self._get_safety_recommendation()
        }
    
    def _get_safety_recommendation(self) -> str:
        """Get safety recommendation based on current metrics."""
        if self.session_data["suspicion_level"] > 8:
            return "HIGH RISK - Take extended break (30+ minutes)"
        elif self.session_data["suspicion_level"] > 5:
            return "MEDIUM RISK - Reduce activity and take short break"
        elif self.session_data["request_count"] > 400:
            return "High activity detected - Consider break"
        else:
            return "Activity levels normal"
