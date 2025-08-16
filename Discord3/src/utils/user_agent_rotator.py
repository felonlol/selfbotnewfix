"""
Advanced User Agent Rotation & Anti-Ban Utility
"""
import random
import time
import hashlib
import base64
from typing import List, Dict, Tuple

class UserAgentRotator:
    """Handles user agent rotation and advanced anti-ban features."""
    
    def __init__(self):
        self.user_agents = [
            # Chrome Windows (Latest versions)
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
            
            # Firefox Windows (Latest versions)
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/120.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
            
            # Chrome Mac (Latest versions)
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            
            # Safari Mac (Latest versions)
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
            
            # Edge Windows (Latest versions)
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
            
            # Chrome Linux (For diversity)
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        ]
        
        self.current_agent = random.choice(self.user_agents)
        self.last_rotation_time = time.time()
        self.rotation_interval = random.randint(180, 420)  # 3-7 minutes (randomized)
        self.request_count = 0
        self.rotation_threshold = random.randint(25, 75)  # 25-75 requests (randomized)
        self.session_start_time = time.time()
        self.fingerprint_rotation_count = 0
    
    def get_current_user_agent(self) -> str:
        """Get the current user agent."""
        return self.current_agent
    
    def should_rotate(self) -> bool:
        """Determine if user agent should be rotated based on advanced criteria."""
        current_time = time.time()
        time_based = (current_time - self.last_rotation_time) > self.rotation_interval
        request_based = self.request_count >= self.rotation_threshold
        random_chance = random.random() < 0.03  # 3% chance on any request (reduced for stealth)
        
        # Additional rotation triggers for anti-detection
        session_duration = current_time - self.session_start_time
        long_session = session_duration > 1800  # 30 minutes sessions trigger rotation
        
        return time_based or request_based or random_chance or long_session
    
    def rotate_user_agent(self) -> str:
        """Rotate to a new user agent with advanced anti-fingerprinting."""
        # Don't pick the same one we're currently using
        available_agents = [ua for ua in self.user_agents if ua != self.current_agent]
        self.current_agent = random.choice(available_agents)
        
        # Reset counters with randomization
        self.last_rotation_time = time.time()
        self.request_count = 0
        self.rotation_interval = random.randint(180, 420)  # Randomize next interval
        self.rotation_threshold = random.randint(25, 75)  # Randomize next threshold
        self.fingerprint_rotation_count += 1
        
        return self.current_agent
    
    def get_randomized_delays(self) -> Tuple[float, float]:
        """Get randomized delay ranges that mimic human behavior."""
        # Different delay patterns based on time of day (more realistic)
        current_hour = time.localtime().tm_hour
        
        if 9 <= current_hour <= 17:  # Work hours - faster responses
            return (0.8, 2.5)
        elif 18 <= current_hour <= 23:  # Evening - medium responses  
            return (1.2, 3.0)
        else:  # Night/early morning - slower responses
            return (2.0, 4.5)
    
    def generate_realistic_fingerprint(self) -> Dict[str, str]:
        """Generate realistic browser fingerprint data."""
        # Simulate screen resolutions common for each OS
        screen_resolutions = [
            "1920x1080", "1366x768", "1536x864", "1440x900", "1600x900",
            "2560x1440", "3840x2160", "1280x720", "1024x768"
        ]
        
        # Generate consistent viewport based on screen resolution
        screen_res = random.choice(screen_resolutions)
        width, height = map(int, screen_res.split('x'))
        viewport_width = width - random.randint(0, 50)
        viewport_height = height - random.randint(100, 200)  # Account for browser UI
        
        return {
            "screen_resolution": screen_res,
            "viewport": f"{viewport_width}x{viewport_height}",
            "color_depth": random.choice(["24", "32"]),
            "timezone_offset": random.choice(["-480", "-420", "-360", "-300", "-240", "0", "60", "120"]),
            "language": random.choice(["en-US", "en-GB", "en-CA", "en-AU"]),
            "platform": random.choice(["Win32", "MacIntel", "Linux x86_64"])
        }
    
    def get_anti_fingerprinting_headers(self) -> Dict[str, str]:
        """Generate headers that resist fingerprinting."""
        fingerprint = self.generate_realistic_fingerprint()
        
        # Generate dynamic X-Super-Properties to avoid detection
        super_props = {
            "os": "Windows" if "Win32" in fingerprint["platform"] else "Mac" if "MacIntel" in fingerprint["platform"] else "Linux",
            "browser": "Chrome",
            "device": "",
            "system_locale": fingerprint["language"].replace("-", "_"),
            "browser_version": "120.0.0.0",
            "os_version": "10" if "Windows" in fingerprint.get("platform", "") else "10.15.7",
            "referrer": "",
            "referring_domain": "",
            "referrer_current": "",
            "referring_domain_current": "",
            "release_channel": "stable",
            "client_build_number": random.randint(260000, 270000),
            "client_event_source": None
        }
        
        # Encode super properties
        super_props_json = str(super_props).replace("'", '"').replace("None", "null")
        super_props_b64 = base64.b64encode(super_props_json.encode()).decode()
        
        return {
            "X-Super-Properties": super_props_b64,
            "X-Debug-Options": "bugReporterEnabled",
            "X-Discord-Locale": fingerprint["language"],
            "X-Discord-Timezone": f"America/New_York",  # Common timezone
            "Origin": "https://discord.com",
            "Referer": "https://discord.com/channels/@me"
        }
    
    def get_user_agent_for_request(self) -> str:
        """Get user agent for a request, rotating if necessary."""
        self.request_count += 1
        
        if self.should_rotate():
            return self.rotate_user_agent()
        
        return self.current_agent
    
    def get_enhanced_headers(self, base_headers: Dict[str, str] = None) -> Dict[str, str]:
        """Get enhanced headers with anti-fingerprinting and realistic browser simulation."""
        if base_headers is None:
            base_headers = {}
        
        enhanced_headers = base_headers.copy()
        
        # Update user agent if needed
        enhanced_headers["User-Agent"] = self.get_user_agent_for_request()
        
        # Get anti-fingerprinting headers
        anti_fp_headers = self.get_anti_fingerprinting_headers()
        enhanced_headers.update(anti_fp_headers)
        
        # Add randomized standard browser headers
        accept_languages = [
            "en-US,en;q=0.9",
            "en-US,en;q=0.9,es;q=0.8", 
            "en-GB,en;q=0.9,en-US;q=0.8",
            "en-US,en;q=0.8"
        ]
        
        # Simulate different browser configurations
        enhanced_headers.update({
            "Accept": "*/*",
            "Accept-Language": random.choice(accept_languages),
            "Accept-Encoding": "gzip, deflate, br",
            "Cache-Control": random.choice(["no-cache", "max-age=0", ""]),
            "Pragma": random.choice(["no-cache", ""]) if random.random() < 0.3 else "",
            "Sec-Ch-Ua": self._generate_sec_ch_ua(),
            "Sec-Ch-Ua-Mobile": "?0", 
            "Sec-Ch-Ua-Platform": self._get_platform_from_ua(enhanced_headers["User-Agent"]),
            "Sec-Fetch-Dest": random.choice(["empty", "document", "script"]),
            "Sec-Fetch-Mode": random.choice(["cors", "navigate", "same-origin"]),
            "Sec-Fetch-Site": random.choice(["same-origin", "cross-site", "none"]),
            "Sec-Fetch-User": "?1" if random.random() < 0.4 else "",
            "Upgrade-Insecure-Requests": "1" if random.random() < 0.6 else "",
            "DNT": "1" if random.random() < 0.2 else "",  # Do Not Track (some users have this)
        })
        
        # Remove empty headers to look more natural
        enhanced_headers = {k: v for k, v in enhanced_headers.items() if v}
        
        return enhanced_headers
    
    def _generate_sec_ch_ua(self) -> str:
        """Generate realistic Sec-Ch-Ua header based on current user agent."""
        chrome_versions = ["120", "119", "118", "117"]
        version = random.choice(chrome_versions)
        
        templates = [
            f'"Not_A Brand";v="8", "Chromium";v="{version}", "Google Chrome";v="{version}"',
            f'"Chromium";v="{version}", "Not)A;Brand";v="99", "Google Chrome";v="{version}"',
            f'"Google Chrome";v="{version}", "Chromium";v="{version}", "Not-A.Brand";v="99"'
        ]
        
        return random.choice(templates)
    
    def _get_platform_from_ua(self, user_agent: str) -> str:
        """Extract platform info from user agent for Sec-Ch-Ua-Platform."""
        if "Windows" in user_agent:
            return '"Windows"'
        elif "Macintosh" in user_agent:
            return '"macOS"'
        elif "Linux" in user_agent:
            return '"Linux"'
        else:
            return '"Windows"'  # Default fallback
    
    def get_rotation_stats(self) -> Dict[str, any]:
        """Get statistics about user agent rotation."""
        return {
            "current_user_agent": self.current_agent,
            "request_count": self.request_count,
            "time_since_last_rotation": time.time() - self.last_rotation_time,
            "total_agents_available": len(self.user_agents)
        }
