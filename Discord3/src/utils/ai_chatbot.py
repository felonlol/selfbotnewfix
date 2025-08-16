"""
AI Chatbot integration using OpenAI GPT.
"""
import asyncio
from openai import AsyncOpenAI
import os
from typing import List, Dict, Any, Optional
from src.utils.styling import Style

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not available, skip loading

class AIChatbot:
    """AI-powered chatbot using OpenAI GPT."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = None
        self.model = "gpt-3.5-turbo"
        self.max_tokens = 150
        self.temperature = 0.9
        
        if self.api_key:
            try:
                self.client = AsyncOpenAI(api_key=self.api_key)
                # Silent initialization - no status messages
            except Exception as e:
                # Silent error handling
                pass
        else:
            # Silent handling of missing API key
            pass
    
    def is_available(self) -> bool:
        """Check if AI chatbot is available."""
        return self.client is not None and self.api_key is not None
    
    async def generate_response(self, message: str, chat_history: List[Dict[str, str]] = None, 
                              user_context: Dict[str, Any] = None) -> str:
        """Generate AI response to a message."""
        if not self.is_available():
            return "AI chatbot is not available. Please configure OpenAI API key."
        
        try:
            # Build conversation context
            messages = self._build_conversation_context(message, chat_history, user_context)
            
            # Generate response using new OpenAI API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                presence_penalty=0.6,
                frequency_penalty=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            Style.print_error(f"AI response generation failed: {e}")
            return "Sorry, I couldn't generate a response right now. Please try again later."
    
    def _build_conversation_context(self, message: str, chat_history: List[Dict[str, str]] = None,
                                  user_context: Dict[str, Any] = None) -> List[Dict[str, str]]:
        """Build conversation context for the AI."""
        messages = [
            {
                "role": "system",
                "content": self._get_system_prompt(user_context)
            }
        ]
        
        # Add chat history for context
        if chat_history:
            for interaction in chat_history[-5:]:  # Last 5 interactions for context
                messages.extend([
                    {"role": "user", "content": interaction['message']},
                    {"role": "assistant", "content": interaction['response']}
                ])
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        return messages
    
    def _get_system_prompt(self, user_context: Dict[str, Any] = None) -> str:
        """Get the system prompt for the AI."""
        base_prompt = """You are a helpful AI assistant integrated into a Discord bot. 
        You should be conversational, friendly, and helpful. Keep responses concise but informative.
        You can help with general questions, provide information, or just have a casual conversation.
        
        Context about the bot:
        - This is a Discord automation bot with various features
        - Users can get Discord user info, Roblox data, server information, etc.
        - Be supportive and engaging in conversations
        
        Guidelines:
        - Keep responses under 150 words
        - Be conversational and friendly
        - If asked about bot features, mention the /info command
        - Don't provide harmful or inappropriate content
        - If unsure about something, say so honestly"""
        
        if user_context:
            username = user_context.get('username', 'User')
            base_prompt += f"\n\nYou're currently talking to {username}."
        
        return base_prompt
    
    async def generate_smart_reply(self, original_message: str, context: str = "") -> str:
        """Generate a smart reply to a message."""
        if not self.is_available():
            return None
        
        try:
            prompt = f"""Generate a short, appropriate reply to this Discord message: "{original_message}"
            
            Context: {context}
            
            Make it:
            - Natural and conversational
            - Under 50 words
            - Appropriate for Discord
            - Engaging but not overly enthusiastic
            
            Reply:"""
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.8
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            Style.print_error(f"Smart reply generation failed: {e}")
            return None
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze the sentiment of text."""
        if not self.is_available():
            return {"sentiment": "neutral", "confidence": 0.0}
        
        try:
            prompt = f"""Analyze the sentiment of this text and respond with just one word: positive, negative, or neutral.
            
            Text: "{text}"
            
            Sentiment:"""
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=0.3
            )
            
            sentiment = response.choices[0].message.content.strip().lower()
            
            return {
                "sentiment": sentiment if sentiment in ["positive", "negative", "neutral"] else "neutral",
                "confidence": 0.8  # Simplified confidence score
            }
            
        except Exception as e:
            Style.print_error(f"Sentiment analysis failed: {e}")
            return {"sentiment": "neutral", "confidence": 0.0}
    
    def set_personality(self, personality: str):
        """Set AI personality (casual, professional, funny, etc.)"""
        personalities = {
            "casual": {"temperature": 0.9, "max_tokens": 150},
            "professional": {"temperature": 0.6, "max_tokens": 200},
            "funny": {"temperature": 1.1, "max_tokens": 120},
            "helpful": {"temperature": 0.7, "max_tokens": 180}
        }
        
        if personality in personalities:
            config = personalities[personality]
            self.temperature = config["temperature"]
            self.max_tokens = config["max_tokens"]
            Style.print_success(f"AI personality set to: {personality}")
        else:
            Style.print_error(f"Unknown personality: {personality}")
    
    async def generate_creative_content(self, prompt: str, content_type: str = "general") -> str:
        """Generate creative content like jokes, stories, etc."""
        if not self.is_available():
            return "AI creativity features are not available."
        
        try:
            creative_prompts = {
                "joke": f"Tell a clean, funny joke about: {prompt}",
                "story": f"Write a very short story (2-3 sentences) about: {prompt}",
                "fact": f"Share an interesting fact related to: {prompt}",
                "advice": f"Give helpful advice about: {prompt}",
                "general": prompt
            }
            
            full_prompt = creative_prompts.get(content_type, prompt)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": full_prompt}],
                max_tokens=200,
                temperature=1.0
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            Style.print_error(f"Creative content generation failed: {e}")
            return "Sorry, I couldn't generate that content right now."
