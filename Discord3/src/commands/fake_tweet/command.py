"""
Fake Tweet command implementation.
"""
import asyncio
import os
import random
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from PIL import Image, ImageDraw, ImageFont
import io
import aiohttp

from src.commands.base import Command
from src.utils.styling import Style

class FakeTweetCommand(Command):
    """Generate fake Twitter-style screenshots."""
    
    def __init__(self, controller):
        super().__init__(controller)
        self.tweet_templates = [
            "Just had the most amazing {food} for {meal}! 😋 #foodie",
            "Why does {activity} always happen to me? 😩",
            "Hot take: {opinion} is actually overrated 🤷‍♂️",
            "Currently {activity} and loving every minute of it! ✨",
            "Can't believe it's already {time_period}! Time flies 🕰️",
            "Shoutout to {person} for being amazing! 💖",
            "Today's mood: {emotion} 💭",
            "Plot twist: {plot_twist} 😱",
            "Life update: {life_update} 🌟",
            "Unpopular opinion: {unpopular_opinion} 🔥"
        ]
        
        self.template_vars = {
            'food': ['pizza', 'sushi', 'tacos', 'pasta', 'burgers', 'ice cream', 'coffee'],
            'meal': ['breakfast', 'lunch', 'dinner', 'brunch', 'a snack'],
            'activity': ['waking up early', 'losing my keys', 'forgetting passwords', 'traffic jams', 'monday mornings'],
            'opinion': ['pineapple on pizza', 'dark mode', 'social media', 'reality TV', 'crypto'],
            'time_period': ['Friday', 'the weekend', 'December', 'summer', 'this year'],
            'person': ['my mom', 'my bestie', 'my dog', 'my coworker', 'that random stranger'],
            'emotion': ['chaotic neutral', 'main character energy', 'tired but make it aesthetic', 'confused but optimistic'],
            'plot_twist': ['I actually like Mondays', 'cats are better than dogs', 'I prefer cold coffee', 'I enjoy small talk'],
            'life_update': ['learning to adult', 'pretending I have my life together', 'still figuring it out', 'embracing the chaos'],
            'unpopular_opinion': ['cereal is better without milk', 'winter is the best season', 'books are better than movies', 'silence is underrated']
        }

    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        """Execute the fake tweet command."""
        try:
            # Get target user info
            if not self.controller.recipient_id:
                await self.controller.send_message("❌ No target user set. Use `/changedm <user_id>` first.")
                return
            
            # Get username from cache or API
            username = await self._get_username()
            
            # Parse arguments
            if args:
                # Custom tweet text provided
                tweet_text = " ".join(args)
            else:
                # Generate random tweet
                tweet_text = self._generate_random_tweet()
            
            Style.print_info(f"🐦 Generating fake tweet for @{username}...")
            
            # Generate the fake tweet image
            image_path = await self._generate_tweet_image(username, tweet_text)
            
            if image_path and os.path.exists(image_path):
                # Send the fake tweet image
                await self.controller.send_file(image_path, f"📱 Fake tweet from @{username}:")
                
                # Clean up the temporary file
                try:
                    os.remove(image_path)
                except:
                    pass
                    
                Style.print_success(f"✅ Fake tweet sent!")
            else:
                await self.controller.send_message("❌ Failed to generate fake tweet image.")
                
        except Exception as e:
            Style.print_error(f"❌ Error in fake tweet command: {e}")
            await self.controller.send_message("❌ Failed to create fake tweet.")

    async def _get_username(self) -> str:
        """Get the username of the target user."""
        try:
            # Try to get from user cache first
            if hasattr(self.controller, 'database_manager') and self.controller.database_manager:
                cached_data = await self.controller.database_manager.get_user_cache(self.controller.recipient_id)
                if cached_data and 'username' in cached_data:
                    return cached_data['username']
            
            # Fallback to API call
            user_data = await self._fetch_user_data(self.controller.recipient_id)
            if user_data and 'username' in user_data:
                return user_data['username']
                
            # Final fallback
            return f"user_{self.controller.recipient_id[:8]}"
            
        except Exception as e:
            Style.print_error(f"Error getting username: {e}")
            return f"user_{self.controller.recipient_id[:8]}"

    async def _fetch_user_data(self, user_id: str) -> Optional[Dict]:
        """Fetch user data from Discord API."""
        try:
            url = f"https://discord.com/api/v10/users/{user_id}"
            headers = {"Authorization": self.controller.session.headers.get("Authorization")}
            
            async with self.controller.session.get(url, headers=headers) as response:
                if response.status == 200:
                    return await response.json()
                    
        except Exception as e:
            Style.print_error(f"Error fetching user data: {e}")
            
        return None

    def _generate_random_tweet(self) -> str:
        """Generate a random tweet using templates."""
        template = random.choice(self.tweet_templates)
        
        # Replace template variables
        for var_type, options in self.template_vars.items():
            if f'{{{var_type}}}' in template:
                template = template.replace(f'{{{var_type}}}', random.choice(options))
                
        return template

    async def _generate_tweet_image(self, username: str, tweet_text: str) -> Optional[str]:
        """Generate a fake tweet image."""
        try:
            # Create image canvas (Twitter-like dimensions)
            width, height = 600, 300
            bg_color = (21, 32, 43)  # Twitter dark theme background
            image = Image.new('RGB', (width, height), bg_color)
            draw = ImageDraw.Draw(image)
            
            # Colors
            text_color = (255, 255, 255)
            username_color = (29, 155, 240)  # Twitter blue
            handle_color = (113, 118, 123)   # Gray
            
            # Try to load fonts (fallback to default if not available)
            try:
                username_font = ImageFont.truetype("arial.ttf", 16)
                handle_font = ImageFont.truetype("arial.ttf", 14)
                tweet_font = ImageFont.truetype("arial.ttf", 18)
                time_font = ImageFont.truetype("arial.ttf", 12)
            except:
                username_font = ImageFont.load_default()
                handle_font = ImageFont.load_default()
                tweet_font = ImageFont.load_default()
                time_font = ImageFont.load_default()
            
            # Profile picture placeholder (circle)
            profile_x, profile_y = 20, 20
            profile_size = 50
            draw.ellipse([profile_x, profile_y, profile_x + profile_size, profile_y + profile_size], 
                        fill=(29, 155, 240))
            
            # Add initials in profile picture
            initials = username[:2].upper()
            bbox = draw.textbbox((0, 0), initials, font=username_font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            text_x = profile_x + (profile_size - text_width) // 2
            text_y = profile_y + (profile_size - text_height) // 2
            draw.text((text_x, text_y), initials, fill=(255, 255, 255), font=username_font)
            
            # Username and handle
            name_x = profile_x + profile_size + 15
            name_y = profile_y + 5
            draw.text((name_x, name_y), username, fill=text_color, font=username_font)
            
            handle_x = name_x
            handle_y = name_y + 20
            draw.text((handle_x, handle_y), f"@{username.lower()}", fill=handle_color, font=handle_font)
            
            # Tweet text (word wrap)
            tweet_x = name_x
            tweet_y = handle_y + 30
            max_width = width - tweet_x - 20
            
            # Simple word wrapping
            words = tweet_text.split()
            lines = []
            current_line = []
            
            for word in words:
                current_line.append(word)
                line_text = " ".join(current_line)
                bbox = draw.textbbox((0, 0), line_text, font=tweet_font)
                line_width = bbox[2] - bbox[0]
                
                if line_width > max_width and len(current_line) > 1:
                    current_line.pop()
                    lines.append(" ".join(current_line))
                    current_line = [word]
            
            if current_line:
                lines.append(" ".join(current_line))
            
            # Draw tweet text
            for i, line in enumerate(lines):
                draw.text((tweet_x, tweet_y + i * 25), line, fill=text_color, font=tweet_font)
            
            # Timestamp
            time_y = tweet_y + len(lines) * 25 + 20
            timestamp = self._generate_fake_timestamp()
            draw.text((tweet_x, time_y), timestamp, fill=handle_color, font=time_font)
            
            # Engagement stats (fake numbers)
            stats_y = time_y + 30
            likes = random.randint(10, 999)
            retweets = random.randint(5, 200)
            replies = random.randint(2, 50)
            
            stats_text = f"💬 {replies}   🔄 {retweets}   ❤️ {likes}"
            draw.text((tweet_x, stats_y), stats_text, fill=handle_color, font=time_font)
            
            # Save image
            temp_path = f"temp_tweet_{username}_{random.randint(1000, 9999)}.png"
            image.save(temp_path, "PNG")
            
            return temp_path
            
        except Exception as e:
            Style.print_error(f"Error generating tweet image: {e}")
            return None

    def _generate_fake_timestamp(self) -> str:
        """Generate a realistic fake timestamp."""
        # Random time in the last 7 days
        days_ago = random.randint(0, 7)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        
        fake_time = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
        
        if days_ago == 0:
            if hours_ago == 0:
                return f"{minutes_ago}m"
            else:
                return f"{hours_ago}h"
        else:
            return fake_time.strftime("%b %d")
