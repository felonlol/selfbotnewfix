"""
Auto Re-add Manager for Discord group chats.
"""
import asyncio
import json
import os
from typing import Dict, Optional, Set
from src.utils.styling import Style

class AutoReaddManager:
    """Manages auto re-adding users to group chats when they leave."""
    
    def __init__(self, controller):
        self.controller = controller
        self.auto_readd_active = False
        self.auto_readd_task: Optional[asyncio.Task] = None
        self.tracked_users: Dict[str, Set[str]] = {}  # {group_chat_id: {user_ids}}
        self.config_file = "data/auto_readd_config.json"
        self.load_config()
    
    def load_config(self):
        """Load auto re-add configuration from file."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    # Convert sets back from lists
                    self.tracked_users = {k: set(v) for k, v in data.get('tracked_users', {}).items()}
                    self.auto_readd_active = data.get('active', False)
        except Exception:
            # Silent error handling
            self.tracked_users = {}
    
    def save_config(self):
        """Save auto re-add configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            data = {
                'tracked_users': {k: list(v) for k, v in self.tracked_users.items()},
                'active': self.auto_readd_active
            }
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception:
            # Silent error handling
            pass
    
    async def toggle_auto_readd(self, group_chat_id: str, user_id: str):
        """Toggle auto re-add for a specific user in a group chat."""
        if group_chat_id not in self.tracked_users:
            self.tracked_users[group_chat_id] = set()
        
        if user_id in self.tracked_users[group_chat_id]:
            # Remove tracking
            self.tracked_users[group_chat_id].remove(user_id)
            if not self.tracked_users[group_chat_id]:
                del self.tracked_users[group_chat_id]
            await self.controller.send_message(f"✅ Stopped auto re-add for user {user_id} in group {group_chat_id}")
        else:
            # Add tracking and check if user needs to be added immediately
            self.tracked_users[group_chat_id].add(user_id)
            
            # Check if user is already in the group
            is_present = await self._check_user_in_group(group_chat_id, user_id)
            
            if not is_present:
                # User is not in the group, add them immediately
                await self.controller.send_message(f"🔄 User {user_id} not in group {group_chat_id}, adding them now...")
                success = await self._add_user_to_group(group_chat_id, user_id)
                if success:
                    await self.controller.send_message(f"✅ Added user {user_id} to group {group_chat_id} and enabled auto re-add")
                else:
                    await self.controller.send_message(f"❌ Failed to add user {user_id} to group {group_chat_id}, but auto re-add is still enabled")
            else:
                await self.controller.send_message(f"✅ Enabled auto re-add for user {user_id} in group {group_chat_id}")
        
        # Start monitoring if we have users to track
        if self.tracked_users and not self.auto_readd_active:
            await self.start_monitoring()
        elif not self.tracked_users and self.auto_readd_active:
            await self.stop_monitoring()
        
        self.save_config()
    
    async def start_monitoring(self):
        """Start monitoring group chats for user departures."""
        if self.auto_readd_active:
            return
            
        self.auto_readd_active = True
        self.auto_readd_task = asyncio.create_task(self._monitor_group_chats())
        # Silent startup
        self.save_config()
    
    async def stop_monitoring(self):
        """Stop monitoring group chats."""
        if not self.auto_readd_active:
            return
            
        self.auto_readd_active = False
        if self.auto_readd_task:
            self.auto_readd_task.cancel()
            self.auto_readd_task = None
        # Silent stop
        self.save_config()
    
    async def _monitor_group_chats(self):
        """Monitor group chats for user departures and re-add them."""
        user_states = {}  # {group_chat_id: {user_id: is_present}}
        
        # Initialize user states - assume all users are present initially
        for group_chat_id, user_ids in self.tracked_users.items():
            user_states[group_chat_id] = {}
            for user_id in user_ids:
                # Don't check initially - assume present to avoid false triggers
                user_states[group_chat_id][user_id] = True
        
        # Wait 2 seconds before starting monitoring to let initialization settle
        await asyncio.sleep(2)
        
        while self.auto_readd_active:
            try:
                for group_chat_id, user_ids in self.tracked_users.items():
                    for user_id in user_ids:
                        # Check if user is still in the group
                        is_present = await self._check_user_in_group(group_chat_id, user_id)
                        was_present = user_states[group_chat_id].get(user_id, True)
                        
                        if was_present and not is_present:
                            # User left the group, try to re-add them immediately
                            success = await self._add_user_to_group(group_chat_id, user_id)
                            if success:
                                await self.controller.send_message(f"✅ Auto re-added user {user_id} to group chat")
                            # Don't show error messages to keep it clean
                        
                        user_states[group_chat_id][user_id] = is_present
                
                # Check every 1 second for instant re-adding
                await asyncio.sleep(1)
                
            except asyncio.CancelledError:
                # Silent cancellation
                break
            except Exception:
                # Silent error handling - continue monitoring
                await asyncio.sleep(5)  # Wait longer after error
    
    async def _check_user_in_group(self, group_chat_id: str, user_id: str) -> bool:
        """Check if a user is present in a group chat."""
        try:
            url = f"https://discord.com/api/v9/channels/{group_chat_id}/recipients"
            async with await self.controller._safe_request("GET", url, "group_check") as response:
                if response.status == 200:
                    recipients = await response.json()
                    user_ids = [recipient.get('id') for recipient in recipients]
                    is_present = any(uid == user_id for uid in user_ids)
                    
                    # Debug output
                    await self.controller.send_message(f"🔧 DEBUG: Group {group_chat_id} has {len(user_ids)} members")
                    await self.controller.send_message(f"🔧 DEBUG: User {user_id} present: {is_present}")
                    
                    return is_present
                elif response.status == 404:
                    await self.controller.send_message(f"❌ Group chat {group_chat_id} not found or no access")
                    await self.controller.send_message("💡 Try using `/autoreadd list` to see available group chats")
                    return True  # Assume present to avoid false positives
                else:
                    await self.controller.send_message(f"❌ Failed to check group members: {response.status}")
                    return True  # Assume present to avoid false positives
        except Exception as e:
            await self.controller.send_message(f"🔧 DEBUG: Exception checking user: {str(e)}")
            return True
    
    async def _add_user_to_group(self, group_chat_id: str, user_id: str) -> bool:
        """Add a user back to a group chat."""
        try:
            # Try the standard group DM endpoint first
            url = f"https://discord.com/api/v9/channels/{group_chat_id}/recipients/{user_id}"
            
            # Try with empty JSON body (some endpoints require this)
            headers = {"Content-Type": "application/json"}
            data = {}
            
            async with await self.controller._safe_request("PUT", url, "group_add", 
                                                           headers=headers, json=data) as response:
                response_text = ""
                try:
                    response_text = await response.text()
                except:
                    pass
                
                await self.controller.send_message(f"🔧 DEBUG: PUT {url}")
                await self.controller.send_message(f"🔧 DEBUG: Status {response.status}, Response: {response_text[:200]}")
                
                if response.status in [200, 204]:
                    await self.controller.send_message(f"✅ Successfully added user {user_id}")
                    return True
                elif response.status == 403:
                    await self.controller.send_message(f"❌ No permission to add user {user_id} (not mutual friends?)")
                    return False
                elif response.status == 404:
                    await self.controller.send_message(f"❌ Group chat {group_chat_id} or user {user_id} not found")
                    await self.controller.send_message("💡 Try using `/autoreadd list` to see available group chats")
                    return False
                else:
                    await self.controller.send_message(f"❌ Failed with status {response.status}")
                    return False
                    
        except Exception as e:
            await self.controller.send_message(f"🔧 DEBUG: Exception adding user: {str(e)}")
            return False
    
    async def list_available_groups(self):
        """List all group chats the bot has access to."""
        try:
            # Get all DM channels (including group chats)
            url = "https://discord.com/api/v9/users/@me/channels"
            async with await self.controller._safe_request("GET", url, "list_channels") as response:
                if response.status == 200:
                    channels = await response.json()
                    group_chats = []
                    
                    for channel in channels:
                        if channel.get('type') == 3:  # Group DM type
                            group_id = channel.get('id')
                            recipients = channel.get('recipients', [])
                            member_count = len(recipients) + 1  # +1 for the bot itself
                            
                            # Get group name or create one from recipients
                            group_name = channel.get('name')
                            if not group_name and recipients:
                                names = [r.get('username', 'Unknown') for r in recipients[:2]]
                                group_name = f"Group with {', '.join(names)}"
                                if len(recipients) > 2:
                                    group_name += f" and {len(recipients) - 2} others"
                            
                            group_chats.append({
                                'id': group_id,
                                'name': group_name or 'Unnamed Group',
                                'members': member_count
                            })
                    
                    if group_chats:
                        await self.controller.send_message("📋 Available Group Chats:")
                        for gc in group_chats:
                            await self.controller.send_message(f"• {gc['name']} (ID: {gc['id']}, {gc['members']} members)")
                    else:
                        await self.controller.send_message("❌ No group chats found. Make sure you're in some group chats first.")
                        
                    return group_chats
                else:
                    await self.controller.send_message(f"❌ Failed to get group chats: {response.status}")
                    return []
        except Exception as e:
            await self.controller.send_message(f"❌ Error getting group chats: {str(e)}")
            return []
    
    def get_status(self) -> Dict:
        """Get current auto re-add status."""
        return {
            "active": self.auto_readd_active,
            "tracked_groups": len(self.tracked_users),
            "total_tracked_users": sum(len(users) for users in self.tracked_users.values()),
            "tracked_users": dict(self.tracked_users)
        }
        """Get current auto re-add status."""
        return {
            "active": self.auto_readd_active,
            "tracked_groups": len(self.tracked_users),
            "total_tracked_users": sum(len(users) for users in self.tracked_users.values()),
            "tracked_users": dict(self.tracked_users)
        }
