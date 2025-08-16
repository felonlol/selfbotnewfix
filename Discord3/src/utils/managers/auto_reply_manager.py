"""
Auto-reply manager for Discord DMs with AI integration.
"""
import asyncio
import random
import time
from typing import Optional, Dict, Any, Set, List
from src.utils.styling import Style

class AutoReplyManager:
    """Manages AI auto-reply functionality for Discord DMs."""
    
    def __init__(self, controller):
        self.controller = controller
        self.auto_reply_active = False
        self.auto_reply_task: Optional[asyncio.Task] = None
        self.reply_delay_min = 0  # No artificial delay - AI generation time is natural
        self.reply_delay_max = 0  # No artificial delay - AI generation time is natural
        self.processed_messages: Set[str] = set()  # Track processed messages to avoid loops
        
        # Enhanced features
        self.conversation_context: List[Dict[str, str]] = []  # Store conversation history
        self.max_context_messages = 10
        self.reply_filters = {
            'min_length': 3,  # Don't reply to very short messages
            'ignore_commands': True,  # Ignore messages starting with /
            'ignore_links': True,  # Ignore messages with URLs
            'cooldown_seconds': 5  # Minimum time between replies
        }
        self.last_reply_time = 0
        self.reply_stats = {
            'total_replies': 0,
            'successful_replies': 0,
            'failed_replies': 0,
            'ignored_messages': 0
        }
        
    async def start(self):
        """Start auto-reply for DMs using AI chatbot."""
        if not self.controller.ai_chat_command or not hasattr(self.controller.ai_chat_command, 'ai_chatbot'):
            Style.print_error("❌ AI Chatbot not initialized. Cannot start auto-reply.")
            return
            
        if self.auto_reply_active:
            Style.print_warning("⚠️ Auto-reply is already active!")
            return
            
        self.auto_reply_active = True
        self.auto_reply_task = asyncio.create_task(self._auto_reply_loop())
        Style.print_success("🤖 Enhanced Auto-reply activated! Bot will respond intelligently to DMs.")
        
        # Reply to the last message immediately when starting
        await self._reply_to_last_message()
        
    async def stop(self):
        """Stop auto-reply functionality."""
        if not self.auto_reply_active:
            Style.print_warning("⚠️ Auto-reply is not active!")
            return
            
        self.auto_reply_active = False
        if self.auto_reply_task:
            self.auto_reply_task.cancel()
            try:
                await self.auto_reply_task
            except asyncio.CancelledError:
                pass
        
        # Print final stats
        self._print_session_stats()
        Style.print_success("🛑 Auto-reply stopped.")
        
    def get_status(self) -> Dict[str, Any]:
        """Get auto-reply status information."""
        return {
            "active": self.auto_reply_active,
            "processed_count": len(self.processed_messages),
            "mode": "Enhanced AI with context",
            "conversation_length": len(self.conversation_context),
            "stats": self.reply_stats.copy(),
            "filters": self.reply_filters.copy()
        }
    
    def update_filters(self, **kwargs):
        """Update reply filters."""
        for key, value in kwargs.items():
            if key in self.reply_filters:
                self.reply_filters[key] = value
                Style.print_success(f"✅ Updated filter {key} = {value}")
    
    def _should_reply_to_message(self, message: Dict[str, Any]) -> tuple[bool, str]:
        """Check if we should reply to a message based on filters."""
        content = message.get('content', '')
        
        # Check cooldown
        if time.time() - self.last_reply_time < self.reply_filters['cooldown_seconds']:
            return False, "cooldown"
        
        # Check minimum length
        if len(content.strip()) < self.reply_filters['min_length']:
            return False, "too_short"
        
        # Check for commands
        if self.reply_filters['ignore_commands'] and content.strip().startswith('/'):
            return False, "command"
        
        # Check for links
        if self.reply_filters['ignore_links'] and ('http://' in content or 'https://' in content):
            return False, "contains_link"
        
        # Check for spam patterns
        if content.count(content[0]) > len(content) * 0.7:  # Mostly repeated characters
            return False, "spam"
        
        return True, "approved"
    
    async def _auto_reply_loop(self):
        """Main auto-reply loop that monitors DMs and responds."""
    # ...removed status message for stealth...
        last_message_id = None
        
        while self.auto_reply_active:
            try:
                # Check for new DMs
                new_messages = await self._get_new_dm_messages(last_message_id)
                
                for message in new_messages:
                    # Skip if we've already processed this message
                    if message['id'] in self.processed_messages:
                        continue
                        
                    # Skip our own messages
                    if message['author']['id'] == self.controller.user_id:
                        continue
                        
                    # Apply filters
                    should_reply, reason = self._should_reply_to_message(message)
                    if not should_reply:
                        self.reply_stats['ignored_messages'] += 1
                        Style.print_scanning(f"🚫 Ignored message ({reason}): {message['content'][:50]}...")
                        self.processed_messages.add(message['id'])
                        continue
                    
                    # Process the message
                    await self._process_dm_for_reply(message)
                    self.processed_messages.add(message['id'])
                    last_message_id = message['id']
                
                # Wait before checking again
                await asyncio.sleep(3)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                Style.print_error(f"❌ Auto-reply error: {e}")
                await asyncio.sleep(5)
                
    async def _get_new_dm_messages(self, after_id=None):
        """Get new DM messages since the last check."""
        if not self.controller.channel_id:
            return []
            
        url = f"{self.controller.BASE_URL}/channels/{self.controller.channel_id}/messages?limit=10"
        if after_id:
            url += f"&after={after_id}"
            
        try:
            async with self.controller.session.get(url) as res:
                if res.status == 200:
                    messages = await res.json()
                    return messages
        except Exception as e:
            Style.print_error(f"❌ Failed to get DM messages: {e}")
            
        return []
        
    async def _process_dm_for_reply(self, message):
        """Process a DM message and generate an AI reply with context."""
        try:
            # Get AI response
            user_message = message['content']
            author_name = message['author'].get('username', 'User')
            message_id = message['id']
            
            Style.print_info(f"💬 {author_name}: {user_message}")
            Style.print_info(f"🤖 Generating contextual AI response...")
            
            # Add to conversation context
            self._add_to_context("user", user_message, author_name)
            
            # Create context-aware prompt
            context_prompt = self._build_context_prompt()
            
            # Generate AI response using the ai_chat_command's chatbot
            ai_response = await self.controller.ai_chat_command.ai_chatbot.generate_response(
                context_prompt or user_message
            )
            
            if ai_response:
                # Add our response to context
                self._add_to_context("assistant", ai_response, "Bot")
                
                # Send the AI response as a reply to the original message
                await self.controller.send_message(content=ai_response, reply_to_message_id=message_id)
                
                self.last_reply_time = time.time()
                self.reply_stats['total_replies'] += 1
                self.reply_stats['successful_replies'] += 1
                
                Style.print_success(f"🤖 Replied to {author_name}: {ai_response}")
            else:
                self.reply_stats['failed_replies'] += 1
                Style.print_error("❌ Failed to generate AI response")
                
        except Exception as e:
            self.reply_stats['failed_replies'] += 1
            Style.print_error(f"❌ Failed to process DM for reply: {e}")
    
    def _add_to_context(self, role: str, content: str, name: str):
        """Add message to conversation context."""
        self.conversation_context.append({
            "role": role,
            "content": content,
            "name": name,
            "timestamp": time.time()
        })
        
        # Keep only recent messages
        if len(self.conversation_context) > self.max_context_messages:
            self.conversation_context = self.conversation_context[-self.max_context_messages:]
    
    def _build_context_prompt(self) -> Optional[str]:
        """Build a context-aware prompt from conversation history."""
        if len(self.conversation_context) < 2:
            return None
        
        context_lines = []
        for msg in self.conversation_context[-5:]:  # Last 5 messages
            role_prefix = msg["name"] if msg["role"] == "user" else "You"
            context_lines.append(f"{role_prefix}: {msg['content']}")
        
        current_message = self.conversation_context[-1]['content']
        context = "\n".join(context_lines[:-1])  # Exclude the current message
        
        return f"Previous conversation:\n{context}\n\nPlease respond to: {current_message}"

    async def _reply_to_last_message(self):
        """Reply to the most recent message from the user when auto-reply starts."""
        try:
            Style.print_info("🔍 Looking for the last message to reply to...")
            
            # Get recent messages
            recent_messages = await self._get_new_dm_messages()
            
            if not recent_messages:
                Style.print_warning("⚠️ No recent messages found to reply to.")
                return
            
            # Find the most recent message from the other user (not from us)
            last_user_message = None
            for message in recent_messages:
                # Skip our own messages and apply filters
                if (message['author']['id'] != self.controller.user_id and 
                    message['id'] not in self.processed_messages):
                    
                    should_reply, reason = self._should_reply_to_message(message)
                    if should_reply:
                        last_user_message = message
                        break
            
            if last_user_message:
                Style.print_info(f"📩 Found last message: \"{last_user_message['content'][:50]}...\"")
                # Process and reply to the last message
                await self._process_dm_for_reply(last_user_message)
                self.processed_messages.add(last_user_message['id'])
            else:
                Style.print_info("💭 No suitable messages found to reply to.")
                
        except Exception as e:
            Style.print_error(f"❌ Failed to reply to last message: {e}")
    
    def _print_session_stats(self):
        """Print session statistics."""
        Style.print_info("📊 Auto-Reply Session Stats:")
        Style.print_info(f"   Total Replies: {self.reply_stats['total_replies']}")
        Style.print_info(f"   Successful: {self.reply_stats['successful_replies']}")
        Style.print_info(f"   Failed: {self.reply_stats['failed_replies']}")
        Style.print_info(f"   Ignored: {self.reply_stats['ignored_messages']}")
        
        if self.reply_stats['total_replies'] > 0:
            success_rate = (self.reply_stats['successful_replies'] / self.reply_stats['total_replies']) * 100
            Style.print_info(f"   Success Rate: {success_rate:.1f}%")
        
        Style.print_info(f"   Context Messages: {len(self.conversation_context)}")
    
    def clear_context(self):
        """Clear conversation context."""
        self.conversation_context.clear()
        Style.print_success("🧹 Conversation context cleared")
