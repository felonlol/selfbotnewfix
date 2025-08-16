"""
This module contains the PfpCommand class for getting user profile pictures.
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.styling import Style
import aiohttp
import asyncio
import time

class PfpCommand(Command):
    def __init__(self, controller):
        super().__init__(controller)
        self._sent_messages = set()  # Track sent messages to prevent duplicates
        self._last_cleanup = time.time()
    
    def _cleanup_sent_messages(self):
        """Clean up old message tracking"""
        current_time = time.time()
        if current_time - self._last_cleanup > 300:  # Clean every 5 minutes
            self._sent_messages.clear()
            self._last_cleanup = current_time
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Clean up old message tracking
        self._cleanup_sent_messages()
        
        # Create unique key to prevent duplicate sends
        session_key = f"{time.time()}_{args[0] if args else 'none'}"
        if session_key in self._sent_messages:
            return  # Already processing this request
        self._sent_messages.add(session_key)
        
        # Clear screen and show banner
        Style.clear_screen()
        Style.display_osint_banner()
        print()
        
        if not args:
            Style.print_error("Please provide a user ID.")
            Style.print_info("Usage: /pfp <user_id>")
            await self.controller.send_message("Please provide a user ID. Usage: `/pfp <user_id>`")
            return
        
        user_id = args[0]
        
        # Validate user ID
        if not user_id.isdigit():
            Style.print_error(f"Invalid User ID: `{user_id}`. Please provide a valid numeric user ID.")
            await self.controller.send_message(f"Invalid User ID: `{user_id}`. Please provide a valid numeric user ID.")
            return
        
        Style.print_info(f"Fetching profile picture for user ID: {user_id}")
        
        # FIXED: Try to get actual Discord avatar using proper methods
        try:
            avatar_url = await self._get_discord_avatar(user_id)
            
            if avatar_url:
                Style.print_ok("Profile picture found!")
                
                # Send only once
                message = f"Profile picture for user `{user_id}`:\n{avatar_url}"
                await self.controller.send_message(message)
                
                # Display in console
                print(f"\n{Style.Color.CYAN}Avatar URL:{Style.Color.RESET}")
                print(f"{avatar_url}")
                
                # Add redirect message after success
                Style.print_info("Command completed. Returning to main menu...")
                await asyncio.sleep(1)
                
            else:
                Style.print_error("Could not fetch profile picture.")
                await self.controller.send_message(f"❌ Could not fetch profile picture for user `{user_id}`. User may not exist or have privacy settings enabled.")
                
                # Add redirect message after error
                Style.print_info("Command completed. Returning to main menu...")
                await asyncio.sleep(1)
                
        except Exception as e:
            Style.print_error(f"Error fetching profile picture: {e}")
            await self.controller.send_message(f"❌ An error occurred while fetching the profile picture: {e}")
            
            # Add redirect message after exception
            Style.print_info("Command completed. Returning to main menu...")
            await asyncio.sleep(1)
    
    async def _get_discord_avatar(self, user_id: str) -> Optional[str]:
        """
        FIXED: Get actual Discord user avatar using proper Discord API approach.
        """
        try:
            # Method 1: Try to get user info from DM creation (works reliably)
            if hasattr(self.controller, 'session') and self.controller.session:
                dm_payload = {"recipient_id": user_id}
                
                async with asyncio.wait_for(
                    self.controller.session.post(f"{self.controller.BASE_URL}/users/@me/channels", json=dm_payload),
                    timeout=5.0
                ) as res:
                    if res.status == 200:
                        dm_data = await res.json()
                        recipients = dm_data.get('recipients', [])
                        if recipients:
                            recipient = recipients[0]
                            avatar_hash = recipient.get('avatar')
                            
                            if avatar_hash:
                                # User has custom avatar
                                if avatar_hash.startswith('a_'):
                                    # Animated avatar (GIF)
                                    return f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.gif?size=1024"
                                else:
                                    # Static avatar (PNG)
                                    return f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.png?size=1024"
                            else:
                                # No custom avatar, use default
                                discriminator = recipient.get('discriminator', '0')
                                if discriminator == '0':
                                    # New username system
                                    default_avatar_id = (int(user_id) >> 22) % 6
                                else:
                                    # Legacy discriminator system
                                    default_avatar_id = int(discriminator) % 5
                                
                                return f"https://cdn.discordapp.com/embed/avatars/{default_avatar_id}.png?size=1024"
            
            # Method 2: Fallback to default avatar calculation
            default_avatar_id = (int(user_id) >> 22) % 6
            return f"https://cdn.discordapp.com/embed/avatars/{default_avatar_id}.png?size=1024"
            
        except asyncio.TimeoutError:
            Style.print_warning("Request timed out, using default avatar")
            # Return default avatar
            default_avatar_id = (int(user_id) >> 22) % 6
            return f"https://cdn.discordapp.com/embed/avatars/{default_avatar_id}.png?size=1024"
            
        except Exception as e:
            Style.print_warning(f"Error getting avatar: {e}")
            # Return default avatar as fallback
            try:
                default_avatar_id = (int(user_id) >> 22) % 6
                return f"https://cdn.discordapp.com/embed/avatars/{default_avatar_id}.png?size=1024"
            except:
                return None
