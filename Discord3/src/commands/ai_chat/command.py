"""
AI Chat command for conversational AI interactions.
"""
import asyncio
from typing import Dict, Any, List, Optional
from src.commands.base.command import Command
from src.utils.styling import Style
from src.utils.ai_chatbot import AIChatbot

class AIChatCommand(Command):
    """Command for AI-powered conversations."""
    
    def __init__(self, controller):
        super().__init__(controller)
        self.db = getattr(controller, 'database_manager', None)
        self.cache = getattr(controller, 'api_cache_manager', None)
        self.session = getattr(controller, 'session', None)
        self.anti_ban_manager = getattr(controller, 'anti_ban', None)
        self.ai_chatbot = AIChatbot()
        self.conversation_mode = False
        self.current_channel = None
        
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute AI chat command.
        
        Args:
            args: Command arguments
            is_remote: Whether command is executed remotely
            message_context: Optional message context
        """
        try:
            if not self.ai_chatbot.is_available():
                Style.print_error("AI Chatbot is not available. Please configure OpenAI API key.")
                return {"success": False, "error": "AI not available"}
            
            # Parse command arguments
            if not args:
                Style.print_error("No message provided for AI chat")
                return {"success": False, "error": "No message provided"}
            
            command_type = args[0].lower() if args else "chat"
            message = " ".join(args[1:]) if len(args) > 1 else args[0] if args else ""
            
            # Get channel and token from controller
            channel_id = self.controller.channel_id
            token = self.controller.token
            
            if command_type == "conversation":
                return await self._start_conversation_mode(channel_id, token, message)
            elif command_type == "smart_reply" and message:
                return await self.smart_reply(channel_id, token, message)
            elif command_type == "creative" and len(args) >= 3:
                content_type = args[1]
                prompt = " ".join(args[2:])
                return await self.generate_creative_content(prompt, content_type)
            else:
                return await self._single_response(channel_id, token, message)
                
        except Exception as e:
            Style.print_error(f"AI Chat command failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def _single_response(self, channel_id: str, token: str, message: str, context: str = "") -> Dict[str, Any]:
        """Handle single AI response."""
        if not message:
            Style.print_error("No message provided for AI chat")
            return {"success": False, "error": "No message provided"}
        
        Style.print_info(f"Getting AI response for: {message[:50]}...")
        
        # Get chat history for context
        chat_history = []
        if self.db:
            chat_history = await self.db.get_chat_history(channel_id, limit=5)
        
        # Get user context
        user_context = {"channel_id": channel_id}
        if self.db:
            user_context.update(await self.db.get_user_context(channel_id))
        
        # Generate AI response
        ai_response = await self.ai_chatbot.generate_response(
            message, chat_history, user_context
        )
        
        # Send response to Discord
        response_result = await self._send_ai_response(channel_id, token, ai_response)
        
        # Store interaction in database
        if self.db and response_result["success"]:
            await self.db.store_chat_interaction(channel_id, message, ai_response)
        
        return {
            "success": response_result["success"],
            "ai_response": ai_response,
            "message_sent": response_result["success"]
        }
    
    async def _start_conversation_mode(self, channel_id: str, token: str, 
                                     initial_message: str = None, context: str = "") -> Dict[str, Any]:
        """Start interactive conversation mode."""
        self.conversation_mode = True
        self.current_channel = channel_id
        
        Style.print_success("🤖 AI Conversation Mode Started!")
        Style.print_info("Type your messages and get AI responses. Type 'exit' to quit.")
        Style.print_info("Commands: 'personality <type>', 'clear', 'history', 'export'")
        
        # Send initial message if provided
        if initial_message:
            await self._single_response(channel_id, token, initial_message, context)
        
        # Start conversation loop
        conversation_count = 0
        while self.conversation_mode:
            try:
                # Get user input
                Style.print_typed("\n💬 You: ", end="")
                user_input = input().strip()
                
                if not user_input:
                    continue
                
                # Handle conversation commands
                if user_input.lower() == 'exit':
                    self.conversation_mode = False
                    Style.print_success("AI conversation ended.")
                    break
                elif user_input.lower() == 'clear':
                    await self._clear_conversation_history(channel_id)
                    continue
                elif user_input.lower() == 'history':
                    await self._show_conversation_history(channel_id)
                    continue
                elif user_input.lower() == 'export':
                    await self._export_conversation(channel_id)
                    continue
                elif user_input.lower().startswith('personality '):
                    personality = user_input.split(' ', 1)[1]
                    self.ai_chatbot.set_personality(personality)
                    continue
                
                # Get AI response
                result = await self._single_response(channel_id, token, user_input, context)
                
                if result["success"]:
                    Style.print_typed(f"🤖 AI: {result['ai_response']}")
                    conversation_count += 1
                else:
                    Style.print_error("Failed to get AI response")
                
                # Add small delay to prevent overwhelming
                await asyncio.sleep(0.5)
                
            except KeyboardInterrupt:
                self.conversation_mode = False
                Style.print_warning("\nConversation interrupted by user.")
                break
            except Exception as e:
                Style.print_error(f"Conversation error: {e}")
                continue
        
        return {
            "success": True,
            "conversation_count": conversation_count,
            "mode": "conversation"
        }
    
    async def _send_ai_response(self, channel_id: str, token: str, response: str) -> Dict[str, Any]:
        """Send AI response to Discord channel."""
        try:
            # Apply rate limiting
            await self.anti_ban_manager.apply_rate_limit("message_send")
            
            url = f"https://discord.com/api/v9/channels/{channel_id}/messages"
            headers = await self.anti_ban_manager.get_headers(token)
            
            # Prepare message payload
            payload = {
                "content": f"🤖 **AI Response:**\n{response}",
                "tts": False
            }
            
            async with self.session.post(url, headers=headers, json=payload) as resp:
                if resp.status == 200:
                    Style.print_success("AI response sent successfully")
                    return {"success": True}
                else:
                    error_text = await resp.text()
                    Style.print_error(f"Failed to send AI response: {resp.status} - {error_text}")
                    return {"success": False, "error": error_text}
                    
        except Exception as e:
            Style.print_error(f"Error sending AI response: {e}")
            return {"success": False, "error": str(e)}
    
    async def _clear_conversation_history(self, channel_id: str):
        """Clear conversation history."""
        if self.db:
            await self.db.clear_chat_history(channel_id)
            Style.print_success("Conversation history cleared")
        else:
            Style.print_warning("No database available to clear history")
    
    async def _show_conversation_history(self, channel_id: str):
        """Show recent conversation history."""
        if not self.db:
            Style.print_warning("No database available for history")
            return
        
        history = await self.db.get_chat_history(channel_id, limit=10)
        
        if not history:
            Style.print_info("No conversation history found")
            return
        
        Style.print_info("📝 Recent Conversation History:")
        for interaction in history:
            Style.print_info(f"You: {interaction['message'][:100]}...")
            Style.print_info(f"AI: {interaction['response'][:100]}...")
            Style.print_info("---")
    
    async def _export_conversation(self, channel_id: str):
        """Export conversation to file."""
        if not self.db:
            Style.print_warning("No database available for export")
            return
        
        try:
            history = await self.db.get_chat_history(channel_id, limit=100)
            
            if not history:
                Style.print_info("No conversation history to export")
                return
            
            filename = f"ai_conversation_{channel_id}_{int(asyncio.get_event_loop().time())}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("AI Conversation Export\n")
                f.write("=" * 50 + "\n\n")
                
                for interaction in history:
                    f.write(f"You: {interaction['message']}\n")
                    f.write(f"AI: {interaction['response']}\n")
                    f.write(f"Time: {interaction.get('timestamp', 'Unknown')}\n")
                    f.write("-" * 30 + "\n\n")
            
            Style.print_success(f"Conversation exported to {filename}")
            
        except Exception as e:
            Style.print_error(f"Failed to export conversation: {e}")
    
    async def smart_reply(self, channel_id: str, token: str, original_message: str, 
                         context: str = "") -> Dict[str, Any]:
        """Generate and send smart reply to a message."""
        try:
            # Generate smart reply
            reply = await self.ai_chatbot.generate_smart_reply(original_message, context)
            
            if reply:
                # Send reply
                result = await self._send_ai_response(channel_id, token, reply)
                return {
                    "success": result["success"],
                    "reply": reply,
                    "original_message": original_message
                }
            else:
                return {"success": False, "error": "Could not generate smart reply"}
                
        except Exception as e:
            Style.print_error(f"Smart reply failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def analyze_message_sentiment(self, message: str) -> Dict[str, Any]:
        """Analyze sentiment of a message."""
        try:
            sentiment_data = await self.ai_chatbot.analyze_sentiment(message)
            Style.print_info(f"Message sentiment: {sentiment_data['sentiment']} ({sentiment_data['confidence']:.1%} confidence)")
            return sentiment_data
        except Exception as e:
            Style.print_error(f"Sentiment analysis failed: {e}")
            return {"sentiment": "neutral", "confidence": 0.0, "error": str(e)}
    
    async def generate_creative_content(self, prompt: str, content_type: str = "general") -> Dict[str, Any]:
        """Generate creative content."""
        try:
            content = await self.ai_chatbot.generate_creative_content(prompt, content_type)
            Style.print_success(f"Generated {content_type} content:")
            Style.print_info(content)
            return {"success": True, "content": content, "type": content_type}
        except Exception as e:
            Style.print_error(f"Creative content generation failed: {e}")
            return {"success": False, "error": str(e)}
    
    def get_help_text(self) -> str:
        """Get help text for the AI chat command."""
        return """
🤖 **AI Chat Command Help**

**Usage:**
- `/aichat <message>` - Get single AI response
- `/aichat conversation` - Start conversation mode
- `/aichat smart_reply <message>` - Generate smart reply
- `/aichat creative <type> <prompt>` - Generate creative content

**Conversation Mode Commands:**
- `exit` - End conversation
- `clear` - Clear history
- `history` - Show recent history
- `export` - Export conversation
- `personality <type>` - Change AI personality

**Personalities:**
- casual, professional, funny, helpful

**Creative Types:**
- joke, story, fact, advice

**Features:**
- Context-aware responses
- Conversation history
- Sentiment analysis
- Smart reply generation
- Multiple personalities
"""
