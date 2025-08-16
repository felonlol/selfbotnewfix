"""
This module contains the main DiscordController class.
"""
import os
import json
import asyncio
import aiohttp
import urllib.parse
import random
import time
from typing import Optional, Dict, Any, List
import sys

# Config removed - using hardcoded values
DEFAULT_CONFIG = {
    "auto_reply": False,
    "auto_readd": False,
    "anti_ban": False,
    "rate_limit": 1.0
}
from src.utils.styling import Style
from src.utils.system import press_any_key_to_continue, log_crash
from src.utils.user_agent_rotator import UserAgentRotator
from src.utils.managers.anti_ban_manager import AntiBanManager
from src.utils.usage_logger import initialize_system_monitor, system_startup_check

# Import all commands from the commands module
from src.commands import (
    InfoCommand,
    UserInfoCommand,
    ChangeDMCommand,
    RobloxScanCommand,
    PurgeCommand,
    RepeatCommand,
    MentionCommand,
    HackCommand,
    ReactCommand,
    AutoReactCommand,
    RobloxInfoCommand,
    AutoLeaveGCCommand,
    AntiBanCommand
)
from src.commands.server_info import ServerInfoCommand
from src.commands.ai_chat.command import AIChatCommand
from src.commands.auto_reply.command import AutoReplyCommand
from src.commands.auto_readd.command import AutoReaddCommand
from src.commands.pfp.command import PfpCommand

# Import new advanced utilities
from src.utils.managers.database_manager import DatabaseManager
from src.utils.smart_rate_limiter import SmartRateLimiter
from src.utils.bulk_delete_api import BulkDeleteAPI
from src.utils.managers.api_cache_manager import APICacheManager
from src.utils.managers.auto_readd_manager import AutoReaddManager

class DiscordController:
    BASE_URL = "https://discord.com/api/v9"
    USERS_ME_URL = f"{BASE_URL}/users/@me"
    USERS_ME_CHANNELS_URL = f"{USERS_ME_URL}/channels"
    USER_PROFILE_URL = f"{BASE_URL}/users/{{user_id}}/profile"
    CHANNEL_URL = f"{BASE_URL}/channels/{{channel_id}}"
    
    @property
    def MESSAGES_URL(self):
        if self.channel_id:
            return f"{self.BASE_URL}/channels/{self.channel_id}/messages"
        return None

    def __init__(self, token=None):
        self.config = self._load_config()
        self.session: Optional[aiohttp.ClientSession] = None
        self.token: Optional[str] = token
        self.recipient_id: Optional[str] = None
        self.channel_id: Optional[str] = None
        self.user_id: Optional[str] = None
        self.current_rate_limit_pause = 0
        
        # Initialize user agent rotator for anti-detection
        self.user_agent_rotator = UserAgentRotator()
        
        # Initialize advanced anti-ban manager
        self.anti_ban = AntiBanManager()
        
        # Initialize advanced systems
        self.database_manager = None
        self.smart_rate_limiter = None
        self.bulk_delete_api = None
        self.api_cache_manager = None
        self.auto_readd_manager = None
        self.ai_chat_command = None
        
        # Initialize systems asynchronously when session is created
        self._systems_initialized = False
        
        # Initialize usage logger
        self._initialize_usage_logger()

        self.commands = {
            "/info": InfoCommand(self), "/userinfo": UserInfoCommand(self),
            "/changedm": ChangeDMCommand(self), "/roblox": RobloxScanCommand(self),
            "/purge": PurgeCommand(self), "/repeat": RepeatCommand(self), 
            "/mention": MentionCommand(self), "/hack": HackCommand(self), 
            "/react": ReactCommand(self), "/autoreact": AutoReactCommand(self),
            "/robloxinfo": RobloxInfoCommand(self), "/autoleavegc": AutoLeaveGCCommand(self),
            "/antiban": AntiBanCommand(self), "/serverinfo": ServerInfoCommand(self),
            "/autoreply": AutoReplyCommand(self), "/autoreadd": AutoReaddCommand(self),
            "/pfp": PfpCommand(self)
            # AI chat command will be added after initialization
        }
    
    def _initialize_usage_logger(self):
        """Initialize the usage logger with webhook configuration"""
        try:
            webhook_config_path = os.path.join("config", "webhook_config.json")
            if os.path.exists(webhook_config_path):
                with open(webhook_config_path, 'r') as f:
                    config = json.load(f)
                
                if config.get("logging_enabled", False) and config.get("webhook_url"):
                    webhook_url = config.get("webhook_url")
                    if webhook_url and webhook_url != "https://discord.com/api/webhooks/YOUR_WEBHOOK_ID/YOUR_WEBHOOK_TOKEN":
                        initialize_system_monitor(webhook_url)
        except Exception:
            # Silently handle any configuration errors
            pass

    async def _anti_detection_delay(self, action_type: str = "general", context: Dict = None):
        """Advanced anti-detection delay with human behavior simulation."""
        # Check if we should take a break
        if self.anti_ban.should_take_break():
            break_duration = self.anti_ban.get_break_duration()
            # Silent break - no status messages
            await asyncio.sleep(break_duration)
            # Silent resume - no status messages
        
        # Get intelligent delay for this action
        delay = self.anti_ban.get_smart_delay(action_type, context)
        
        # Use user agent rotator's time-based delays if available
        if hasattr(self.user_agent_rotator, 'get_randomized_delays'):
            min_delay, max_delay = self.user_agent_rotator.get_randomized_delays()
            delay = max(delay, random.uniform(min_delay * 0.3, max_delay * 0.3))
        
        await asyncio.sleep(delay)
        
        # Update anti-ban tracking
        self.anti_ban.session_data["request_count"] += 1
        self.anti_ban.session_data["last_activity"] = time.time()
        self.anti_ban.session_data["activity_pattern"].append(time.time())
    
    async def _initialize_advanced_systems(self):
        """Initialize advanced systems with database and caching."""
        if self._systems_initialized:
            return
        
        try:
            # Initialize database manager
            try:
                self.database_manager = DatabaseManager()
                await self.database_manager.initialize()
            except Exception as e:
                self.database_manager = None
            
            # Initialize smart rate limiter
            try:
                self.smart_rate_limiter = SmartRateLimiter(self.database_manager)
            except Exception as e:
                self.smart_rate_limiter = None
            
            # Initialize API cache manager
            try:
                self.api_cache_manager = APICacheManager(self.database_manager)
            except Exception as e:
                self.api_cache_manager = None
            
            # Initialize bulk delete API (disabled - using standard purge)
            try:
                # self.bulk_delete_api = BulkDeleteAPI(self.session, self.smart_rate_limiter)
                self.bulk_delete_api = None  # Force use of standard purge
            except Exception as e:
                self.bulk_delete_api = None
            
            # Initialize AI chat command
            try:
                self.ai_chat_command = AIChatCommand(self)
                
                # Add AI chat command to commands
                self.commands["/aichat"] = self.ai_chat_command
            except Exception as e:
                self.ai_chat_command = None
            
            # Initialize auto re-add manager
            try:
                self.auto_readd_manager = AutoReaddManager(self)
            except Exception as e:
                self.auto_readd_manager = None
            
            self._systems_initialized = True
            
        except Exception as e:
            # Silent error handling - continue with basic functionality
            pass

    async def _safe_request(self, method: str, url: str, action_type: str = "general", **kwargs):
        """Make a request with comprehensive anti-detection and rate limiting."""
        # Use smart rate limiter if available
        if self.smart_rate_limiter:
            await self.smart_rate_limiter.wait_for_rate_limit(action_type)
        else:
            # Fallback to basic rate limiting
            can_proceed, wait_time = self.anti_ban.check_rate_limit(action_type)
            if not can_proceed:
                Style.print_info(f"⏳ Rate limit protection: waiting {wait_time:.1f}s...")
                await asyncio.sleep(wait_time)
        
        # Apply anti-detection delay
        await self._anti_detection_delay(action_type, kwargs.get('context'))
        
        # Get enhanced headers with rotated user agent
        current_headers = kwargs.get('headers', {})
        enhanced_headers = self.user_agent_rotator.get_enhanced_headers(current_headers)
        kwargs['headers'] = enhanced_headers
        
        # Make the request
        response = await getattr(self.session, method.lower())(url, **kwargs)
        
        # Record success for smart rate limiter
        if self.smart_rate_limiter:
            success = 200 <= response.status < 300
            await self.smart_rate_limiter.record_success(action_type, success)
            
            # Handle rate limiting
            if response.status == 429:
                retry_after = 5.0  # Default
                try:
                    rate_limit_data = await response.json()
                    retry_after = rate_limit_data.get('retry_after', 5.0)
                except:
                    pass
                await self.smart_rate_limiter.record_rate_limit_hit(action_type, retry_after)
        
        return response

    def _load_config(self) -> Dict[str, Any]:
        if not os.path.exists("config/config.json"):
            Style.print_info("Config file not found, creating one.")
            os.makedirs("config", exist_ok=True)
            with open("config/config.json", "w") as f: json.dump(DEFAULT_CONFIG, f, indent=4)
            return DEFAULT_CONFIG
        try:
            with open("config/config.json", "r") as f: return json.load(f)
        except json.JSONDecodeError:
            Style.print_error("Error decoding config/config.json. Using default config.")
            return DEFAULT_CONFIG

    async def _get_username_from_id(self, user_id: str) -> str:
        """OPTIMIZED: Get username from user ID with instant cache lookup and fast API calls."""
        cache_file = "data/username_cache.json"
        
        # INSTANT: Check cache first for immediate results
        try:
            if os.path.exists(cache_file):
                with open(cache_file, "r") as f:
                    cache = json.load(f)
                    if user_id in cache:
                        return f"@{cache[user_id]}"  # INSTANT cache hit
        except:
            pass
        
        # FAST: Try to get username from DM channel info with optimized timeout
        try:
            if self.session and not self.session.closed:
                # FAST: Get DM channel with user with minimal timeout
                dm_payload = {"recipient_id": user_id}
                
                # Use asyncio.wait_for for fast timeout
                try:
                    res = await asyncio.wait_for(
                        self.session.post(f"{self.BASE_URL}/users/@me/channels", json=dm_payload),
                        timeout=2.0  # FAST: 2 second timeout instead of default
                    )
                    async with res:
                        if res.status == 200:
                            dm_data = await res.json()
                            recipients = dm_data.get('recipients', [])
                            if recipients:
                                recipient = recipients[0]
                                username = recipient.get('username')
                                global_name = recipient.get('global_name')
                                
                                # FAST: Cache the username for future instant access
                                display_name = global_name if global_name else username
                                if display_name:
                                    cache = {}
                                    try:
                                        if os.path.exists(cache_file):
                                            with open(cache_file, "r") as f:
                                                cache = json.load(f)
                                    except:
                                        pass
                                    
                                    cache[user_id] = display_name
                                    os.makedirs("data", exist_ok=True)
                                    with open(cache_file, "w") as f:
                                        json.dump(cache, f, indent=2)
                                    
                                    return f"@{display_name}"
                except asyncio.TimeoutError:
                    # FAST: Don't wait if API is slow
                    pass
        except Exception as e:
            pass
        
        # INSTANT: Return fallback format immediately
        return f"User #{user_id[-4:]}"  # Show last 4 digits for recognition

    def _get_credential(self, file_path: str, prompt: str, is_secret: bool = False) -> str:
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                data = f.read().strip()
            masked_data = data[:2] + '...' + data[-4:] if is_secret and len(data) > 6 else data
            
            # INSTANT: Show prompt immediately without delays
            print(f"Saved {prompt} ({masked_data}) found. Use? (y/n) -> ", end='', flush=True)
            response = input().strip().lower()
            
            if response in ['y', 'yes', '']:
                return data

        prompt_text = f"Enter your {prompt}"
        if is_secret:
            prompt_text += " (input will be visible) -> "
        else:
            prompt_text += " -> "
        
        user_input = Style.print_input_prompt(prompt_text)
        with open(file_path, "w") as f:
            f.write(user_input)
        return user_input

    async def _get_recipient_credential(self) -> str:
        """INSTANT: Get recipient ID with immediate display - no waiting for username lookup."""
        file_path = "data/recipient_id.txt"
        
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                data = f.read().strip()
            
            # INSTANT: Get cached username immediately if available
            cached_username = self._get_cached_username(data)
            
            if cached_username:
                # INSTANT: Show with cached username
                print(f"Saved target user {cached_username} found. Use? (y/n) -> ", end='', flush=True)
            else:
                # INSTANT: Show with ID immediately - no waiting
                print(f"Saved target user #{data[-4:]} found. Use? (y/n) -> ", end='', flush=True)
            
            response = input().strip().lower()
            
            if response in ['y', 'yes', '']:
                # If we didn't have cached username, try to get it now in background
                if not cached_username:
                    asyncio.create_task(self._background_cache_username(data))
                return data

        prompt_text = "Enter target User ID (right-click user in Discord → Copy ID) -> "
        user_input = Style.print_input_prompt(prompt_text)
        
        # Save the user ID directly without nickname prompt
        with open(file_path, "w") as f:
            f.write(user_input)
        return user_input
    
    def _get_cached_username(self, user_id: str) -> str:
        """INSTANT: Get username from cache only - no API calls."""
        cache_file = "data/username_cache.json"
        try:
            if os.path.exists(cache_file):
                with open(cache_file, "r") as f:
                    cache = json.load(f)
                    if user_id in cache:
                        return f"@{cache[user_id]}"
        except:
            pass
        return ""
    
    async def _background_cache_username(self, user_id: str):
        """Background task to cache username without blocking."""
        try:
            # Use the existing optimized function in background
            await self._get_username_from_id(user_id)
        except:
            pass

    async def _preload_user_cache(self):
        """FAST: Preload user cache for instant access to commonly used users."""
        cache_file = "data/username_cache.json"
        recipient_file = "data/recipient_id.txt"
        
        # FAST: Create background task to preload without blocking
        try:
            # Check if we have a saved recipient to preload
            if os.path.exists(recipient_file):
                with open(recipient_file, "r") as f:
                    recipient_id = f.read().strip()
                    
                # FAST: Create background task for preloading
                if recipient_id and self.session and not self.session.closed:
                    asyncio.create_task(self._background_cache_user(recipient_id))
                    
        except Exception:
            pass  # Don't block on cache preloading errors
    
    async def _background_cache_user(self, user_id: str):
        """FAST: Background task to cache user data without blocking main flow."""
        try:
            # FAST: Use the optimized username lookup in background
            await self._get_username_from_id(user_id)
        except Exception:
            pass  # Silent fail for background tasks

    async def initialize(self):
        """Initializes the controller, session, and user data."""
        # Get enhanced headers with user agent rotation
        base_headers = {"Authorization": self.token}
        headers = self.user_agent_rotator.get_enhanced_headers(base_headers)
        
        self.session = aiohttp.ClientSession(headers=headers)
        
        # Initialize advanced systems after session creation
        await self._initialize_advanced_systems()

        # FAST: Start preloading user cache in background for instant access
        asyncio.create_task(self._preload_user_cache())

        if not await self._validate_token():
            Style.print_error("The provided token is invalid (password may have been changed).")
            
            # Offer to find a new token
            if Style.print_input_prompt("Would you like to automatically find a new token? (y/n) -> ").lower() == 'y':
                new_token = await self._find_and_validate_new_token()
                if new_token:
                    self.token = new_token
                    # Update session with new token and rotated user agent
                    await self.session.close()
                    base_headers = {"Authorization": self.token}
                    headers = self.user_agent_rotator.get_enhanced_headers(base_headers)
                    self.session = aiohttp.ClientSession(headers=headers)
                    
                    # Re-initialize advanced systems after session recreation
                    self._systems_initialized = False
                    await self._initialize_advanced_systems()
                    
                    # Save new token
                    os.makedirs("data", exist_ok=True)
                    with open("data/token.txt", "w") as f:
                        f.write(new_token)
                    Style.print_success("New token saved to data/token.txt")
                else:
                    Style.print_error("Could not find a valid new token.")
                    await self.session.close()
                    press_any_key_to_continue()
                    sys.exit(1)
            else:
                Style.print_info("Please update your token manually or delete data/token.txt to start fresh.")
                await self.session.close()
                press_any_key_to_continue()
                sys.exit(1)

        # Get user info instead of just ID
        user_info = await self._get_self_user_info()
        if not user_info:
            Style.print_error("Could not retrieve user information. Exiting.")
            await self.session.close()
            press_any_key_to_continue()
            sys.exit(1)
        
        self.user_id = user_info.get('id')
        username = user_info.get('username', 'Unknown')
        global_name = user_info.get('global_name')
        display_name = global_name if global_name else username
        
        # Silent login - no status messages

        if not self.recipient_id:
            self.recipient_id = await self._get_recipient_credential()
        
        await self.change_dm_target(self.recipient_id, show_message=False)  # Silent during startup
        
        # Show anti-ban status
        stats = self.anti_ban.get_comprehensive_stats()
        
        # Initialization complete - main_menu will handle the banner and messages

    async def _validate_token(self) -> bool:
        """Checks if the current token is valid by making a request to a protected endpoint."""
        # Silent token validation - no status messages
        try:
            async with await self._safe_request("GET", self.USERS_ME_URL) as res:
                if res.status == 200:
                    return True
                else:
                    return False
        except aiohttp.ClientError as e:
            # Silent error handling
            return False
            return False

    async def _find_and_validate_new_token(self) -> Optional[str]:
        """Finds and validates a new Discord token automatically."""
        try:
            Style.print_info("Searching for a new valid Discord token...")
            
            # Import token grabber
            from src.utils.token_grabber import TokenGrabber
            
            grabber = TokenGrabber()
            found_token = grabber.find_token()
            
            if not found_token:
                Style.print_error("No tokens found automatically.")
                return None
            
            # Validate the found token and get user info
            headers = {"Authorization": found_token}
            async with aiohttp.ClientSession(headers=headers) as temp_session:
                async with temp_session.get("https://discord.com/api/v9/users/@me") as resp:
                    if resp.status == 200:
                        user_data = await resp.json()
                        username = user_data.get('username', 'Unknown')
                        discriminator = user_data.get('discriminator', '0000')
                        global_name = user_data.get('global_name')
                        user_id = user_data.get('id', 'Unknown')
                        
                        display_name = global_name if global_name else f"{username}#{discriminator}"
                        
                        Style.print_success(f"Found valid token for: {display_name} (ID: {user_id})")
                        confirm = Style.print_input_prompt(f"Use this token for {display_name}? (y/n) -> ").lower()
                        
                        if confirm == 'y':
                            Style.print_success(f"New token confirmed for {display_name}")
                            return found_token
                        else:
                            Style.print_info("Token declined by user.")
                            return None
                    else:
                        Style.print_error("Found token but it's also invalid.")
                        return None
                        
        except Exception as e:
            Style.print_error(f"Error during token search: {e}")
            return None

    async def _get_self_user_info(self) -> Optional[dict]:
        """Fetches the user info (ID, username, etc.) of the account associated with the token."""
        try:
            async with self.session.get(self.USERS_ME_URL) as res:
                if res.status == 200:
                    data = await res.json()
                    return data
                else:
                    Style.print_error(f"Could not fetch self user data (Status: {res.status}).")
                    return None
        except aiohttp.ClientError as e:
            Style.print_error(f"Network error while getting self user info: {e}")
            return None

    async def _get_self_user_id(self) -> Optional[str]:
        """Fetches the user ID of the account associated with the token."""
        try:
            async with self.session.get(self.USERS_ME_URL) as res:
                if res.status == 200:
                    data = await res.json()
                    return data.get('id')
                else:
                    Style.print_error(f"Could not fetch self user data (Status: {res.status}).")
                    return None
        except aiohttp.ClientError as e:
            Style.print_error(f"Network error while getting self user ID: {e}")
            return None

    async def _get_dm_channel(self, user_id: str, quiet: bool = False) -> Optional[str]:
        """Opens or retrieves a DM channel with a user and returns the channel ID."""
        if not quiet:
            Style.print_info(f"Opening DM with user {user_id}...")
        payload = {"recipient_id": user_id}
        headers = {"Authorization": self.session.headers.get("Authorization"), "Content-Type": "application/json"}
        try:
            async with self.session.post(self.USERS_ME_CHANNELS_URL, json=payload, headers=headers) as res:
                if res.status == 200:
                    data = await res.json()
                    if not quiet:
                        Style.print_success(f"Successfully opened DM channel: {data['id']}")
                    return data['id']
                else:
                    if not quiet:
                        Style.print_error(f"Failed to open DM channel (Status: {res.status}).")
                    return None
        except aiohttp.ClientError as e:
            if not quiet:
                Style.print_error(f"Network error while opening DM: {e}")
            return None

    async def send_message(self, content: Optional[str] = None, file_path: Optional[str] = None, message: Optional[str] = None, reply_to_message_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Sends a message or a file to the current DM channel."""
        if not self.MESSAGES_URL:
            Style.print_error("Cannot send message, channel not set.")
            return None

        # Use message parameter if provided, otherwise fall back to content
        actual_content = message if message is not None else content

        try:
            # Send message with file
            if file_path and os.path.exists(file_path):
                Style.print_info(f"Sending file attachment: {os.path.basename(file_path)}")
                try:
                    # Use the exact same approach as the old script
                    data = aiohttp.FormData()
                    
                    # Add payload_json field with reply reference if we have content
                    payload_data = {}
                    if actual_content:
                        payload_data["content"] = actual_content
                    if reply_to_message_id:
                        payload_data["message_reference"] = {"message_id": reply_to_message_id}
                    
                    if payload_data:
                        data.add_field('payload_json', json.dumps(payload_data))
                    
                    # Add the file using the same pattern as the old script
                    with open(file_path, 'rb') as f:
                        data.add_field('file',
                                       f,
                                       filename=os.path.basename(file_path),
                                       content_type='text/plain')
                        
                        # Create headers without Content-Type for multipart uploads
                        upload_headers = {"Authorization": self.session.headers.get("Authorization")}
                        
                        # Send the request while the file is still open, with proper headers
                        async with self.session.post(self.MESSAGES_URL, data=data, headers=upload_headers) as res:
                            if res.status == 200:
                                # Removed the "File attachment sent successfully!" message
                                return await self._handle_response(res)
                            else:
                                error_text = await res.text()
                                Style.print_error(f"Discord API error: Status {res.status}, Response: {error_text}")
                                return await self._handle_response(res)
                        
                except Exception as e:
                    Style.print_error(f"Error sending file attachment: {e}")
                    # Fallback: embed file contents inside a code block
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='replace') as tf:
                            file_content = tf.read()
                        final_content = f"{actual_content or ''}\n```\n{file_content}\n```".strip()
                        # Limit content to Discord's 2000 character limit
                        if len(final_content) > 2000:
                            final_content = final_content[:1990] + "...\n```"
                        
                        payload = {'content': final_content}
                        Style.print_info("Falling back to code block due to attachment failure")
                        async with self.session.post(self.MESSAGES_URL, json=payload) as res:
                            return await self._handle_response(res)
                    except Exception as fallback_error:
                        Style.print_error(f"Fallback also failed: {fallback_error}")
                        if actual_content:
                            payload = {'content': f"{actual_content}\n(Error attaching file: {e})"}
                            async with self.session.post(self.MESSAGES_URL, json=payload) as res:
                                return await self._handle_response(res)
                        return None
            
            # Send regular message without file
            else:
                if file_path and not os.path.exists(file_path):
                    Style.print_error(f"File not found: {file_path}")
                
                payload = {}
                if actual_content:
                    payload["content"] = actual_content
                if reply_to_message_id:
                    payload["message_reference"] = {"message_id": reply_to_message_id}
                    
                headers = {"Authorization": self.session.headers.get("Authorization"), "Content-Type": "application/json"}
                async with self.session.post(self.MESSAGES_URL, json=payload, headers=headers) as res:
                    return await self._handle_response(res)
        except aiohttp.ClientError as e:
            Style.print_error(f"Network error while sending message: {e}")
            return None
        except Exception as e:
            log_crash(e)
            Style.print_error(f"An unexpected error occurred in send_message: {e}")
            return None
            
    async def send_file(self, file_path: str, message: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Send a file as an attachment with an optional message."""
        return await self.send_message(content=message, file_path=file_path)

    async def edit_message(self, message_id: str, content: str) -> Optional[Dict[str, Any]]:
        """Edits an existing message."""
        if not self.channel_id: return None
        url = f"{self.CHANNEL_URL.format(channel_id=self.channel_id)}/messages/{message_id}"
        payload = {"content": content}
        headers = {"Authorization": self.session.headers.get("Authorization"), "Content-Type": "application/json"}
        try:
            async with self.session.patch(url, json=payload, headers=headers) as res:
                return await self._handle_response(res)
        except aiohttp.ClientError as e:
            Style.print_error(f"Network error while editing message: {e}")
            return None

    async def delete_message(self, message_id: str) -> bool:
        """Deletes a message with progressive rate limit handling."""
        if not self.channel_id: return False
        url = f"{self.CHANNEL_URL.format(channel_id=self.channel_id)}/messages/{message_id}"
        
        # Initialize rate limit delay if not exists
        if not hasattr(self, 'rate_limit_delay'):
            self.rate_limit_delay = 5.0  # Start with 5 seconds
        
        try:
            async with self.session.delete(url) as res:
                if res.status == 204:
                    return True
                elif res.status == 429:  # Rate limited
                    # Ensure we're on a new line for the warning
                    print()
                    
                    # Use current delay and show it
                    Style.print_warning(f"Rate limited. Waiting {self.rate_limit_delay:.1f}s...")
                    await asyncio.sleep(self.rate_limit_delay)
                    
                    # Increase delay for next rate limit
                    self.rate_limit_delay += 5.0
                    
                    # Debug: Show new delay (remove this line later if you want)
                    # print(f"[DEBUG] Rate limit delay increased to {self.rate_limit_delay:.1f}s")
                    
                    # Try once more after the delay
                    async with self.session.delete(url) as retry_res:
                        if retry_res.status == 204:
                            return True
                        elif retry_res.status == 429:
                            # Still rate limited after delay, increase more aggressively
                            self.rate_limit_delay += 5.0
                            return False
                        else:
                            return False
                elif res.status in [403, 404]:
                    # Forbidden or not found - don't retry
                    return False
                else:
                    # Other error
                    return False
                    
        except aiohttp.ClientError:
            return False

    async def react_to_message(self, message_id: str, emoji: str):
        """Reacts to a message with an emoji."""
        if not self.channel_id: return
        # URL encode the emoji to handle special characters
        encoded_emoji = urllib.parse.quote(emoji)
        url = f"{self.CHANNEL_URL.format(channel_id=self.channel_id)}/messages/{message_id}/reactions/{encoded_emoji}/@me"
        try:
            async with self.session.put(url) as res:
                if res.status != 204:
                    Style.print_error(f"Failed to react (Status: {res.status})")
        except aiohttp.ClientError as e:
            Style.print_error(f"Network error while reacting: {e}")

    async def change_dm_target(self, new_user_id: str, show_message: bool = True):
        """Changes the DM target to a new user."""
        if not new_user_id or not new_user_id.isdigit():
            if show_message:
                Style.print_error("Invalid user ID provided.")
            return

        channel = await self._get_dm_channel(new_user_id, quiet=not show_message)
        if channel:
            self.recipient_id = new_user_id
            self.channel_id = channel
            os.makedirs("data", exist_ok=True)
            with open("data/recipient_id.txt", "w") as f:
                f.write(new_user_id)
            if show_message:
                Style.print_success(f"DM target changed to {new_user_id}")
        else:
            if show_message:
                Style.print_error(f"Could not establish DM with {new_user_id}")




    async def _handle_response(self, res: aiohttp.ClientResponse) -> Optional[Dict[str, Any]]:
        """Handles JSON response from Discord API, including rate limiting."""
        if 200 <= res.status < 300:
            self.current_rate_limit_pause = 0
            return await res.json()
        
        elif res.status == 429: # Rate limited
            retry_after = (await res.json()).get("retry_after", 1.0)
            self.current_rate_limit_pause = retry_after
            Style.print_error(f"We are being rate-limited. Pausing for {retry_after:.2f}s...")
            await asyncio.sleep(retry_after)
            return None # Indicate failure
        
        elif res.status == 401: # Unauthorized
            Style.print_error("Authentication failed (401 Unauthorized). Your token is likely invalid.")
            return None
            
        elif res.status == 403: # Forbidden
            Style.print_error("Action forbidden (403). You may not have permission or the user blocked you.")
            return None
            
        else:
            try:
                error_data = await res.json()
                Style.print_error(f"API Error (Status: {res.status}): {error_data.get('message', 'No message')}")
            except Exception:
                Style.print_error(f"API Error (Status: {res.status}): {await res.text()}")
            return None

    async def _handle_command(self, command_str: str, is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        """Parses and executes a command."""
        parts = command_str.strip().split()
        command_name = parts[0].lower()
        args = parts[1:]

        if command_name in self.commands:
            command_obj = self.commands[command_name]
            try:
                # Log command usage - DISABLED for stealth mode
                # asyncio.create_task(log_command_usage(command_name.replace("/", ""), f"Remote: {is_remote}"))
                
                await command_obj.execute(args, is_remote, message_context)
            except Exception as e:
                log_crash(e)
                await self.send_message(f"An error occurred while executing `{command_name}`: {e}")
        else:
            if not is_remote:
                await self.send_message(f"Unknown command: `{command_name}`. Type `/info` for help.")

    def run(self):
        """Synchronous entry point to start the Discord controller."""
        try:
            asyncio.run(self.main_menu())
        except KeyboardInterrupt:
            Style.print_info("Bot stopped by user.")
        except Exception as e:
            Style.print_error(f"Error running Discord controller: {e}")
            log_crash(e)
        finally:
            # Ensure session is closed
            if hasattr(self, 'session') and self.session and not self.session.closed:
                try:
                    asyncio.run(self.session.close())
                except:
                    pass

    async def main_menu(self):
        """The main interactive loop for the user with RedTiger-style menu."""
        # Initialize the controller first
        await self.initialize()
        
        # Start the remote control checker in the background
        remote_control_task = asyncio.create_task(self._start_remote_control())
        
        # Small delay to prevent output collision
        await asyncio.sleep(0.1)

        loop = asyncio.get_running_loop()
        while True:
            try:
                # Display RedTiger-style command grid and get choice
                choice = await loop.run_in_executor(None, Style.display_command_grid)
                
                if not choice:
                    continue
                if choice == 'exit':
                    break
                elif choice == 'info':
                    await self._handle_command('/info', is_remote=False)
                elif choice == 'help':
                    await self._handle_command('/info', is_remote=False)
                elif choice.startswith('/'):
                    await self._handle_command(choice, is_remote=False)
                else:
                    # If it's not a command, send it as a message
                    await self.send_message(content=choice)
                    Style.print_success("Message sent.")

            except (EOFError, KeyboardInterrupt):
                break
        
        # Cleanup
        remote_control_task.cancel()
        if hasattr(self, 'auto_react_task') and self.auto_react_task:
            self.auto_react_task.cancel()
        if self.session and not self.session.closed:
            await self.session.close()
        Style.print_info("Session closed. Goodbye!")

    async def _start_remote_control(self):
        """Starts the background task to check for remote commands."""
        # Wait for session to be initialized
        while not self.session or self.session.closed:
            await asyncio.sleep(0.5)
        
        # Silent startup - no status message to prevent text collision
        last_message_id = None
        check_interval = self.config.get("remote_check_interval_s", 1.5)

        # Fetch the last message ID to avoid processing old commands on startup
        try:
            if self.session and not self.session.closed and self.MESSAGES_URL:
                async with self.session.get(f"{self.MESSAGES_URL}?limit=1") as res:
                    if res.status == 200:
                        messages = await res.json()
                        if messages:
                            last_message_id = messages[0]['id']
        except Exception as e:
            Style.print_error(f"Initial message fetch failed for remote control: {e}")

        while True:
            try:
                # Check if session is still valid
                if not self.session or self.session.closed:
                    Style.print_error("Session closed, stopping remote control")
                    break
                    
                await self._check_for_remote_commands(last_message_id)
                # The ID of the last processed message is updated inside the check function
                # This is a simplified view; the actual implementation needs to return the new ID
                await asyncio.sleep(check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                Style.print_error(f"Error in remote control loop: {e}")
                await asyncio.sleep(10) # Wait longer on error

    async def _check_for_remote_commands(self, last_id: Optional[str]):
        """Checks for and executes commands sent by the target user."""
        # Check if session is valid
        if not self.session or self.session.closed:
            return
            
        if not self.MESSAGES_URL:
            return
            
        url = f"{self.MESSAGES_URL}?limit=10"
        if last_id:
            url += f"&after={last_id}"

        try:
            async with self.session.get(url) as res:
                if res.status != 200:
                    return # Silently fail to avoid spamming console

                messages = await res.json()
                if not messages:
                    return

                # Filter for command messages from the recipient
                command_messages = [
                    msg for msg in messages
                    if msg['author']['id'] == self.recipient_id and msg['content'].startswith('/')
                ]

                for msg in command_messages:
                    Style.print_info(f"Received remote command: {msg['content']}")
                    await self._handle_command(msg['content'], is_remote=True, message_context=msg)
                    last_id = msg['id'] # Update to the latest processed message

        except Exception as e:
            # Don't log common network errors, but do log unexpected ones
            if not isinstance(e, aiohttp.ClientError):
                log_crash(e)


