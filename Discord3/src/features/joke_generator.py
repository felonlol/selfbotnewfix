"""
This module contains the JokeGenerator class for the /hack command.
"""
from __future__ import annotations
import random
import string
import base64
import asyncio
from typing import Dict, Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from src.controllers.discord_controller import DiscordController

class JokeGenerator:
    """Handles the logic for generating and sending the '/hack' command content."""
    
    @staticmethod
    def generate_fake_token(user_id: str) -> str:
        first_part = base64.b64encode(user_id.encode()).decode().replace('=', '')
        second_part = ''.join(random.choices(string.ascii_letters + string.digits + '-_', k=6))
        third_part = ''.join(random.choices(string.ascii_letters + string.digits + '-_', k=38))
        return f"mfa.{first_part}.{second_part}.{third_part}"

    @staticmethod
    def generate_joke_content(target_id: str, profile_data: Dict[str, Any]) -> str:
        user = profile_data.get('user', {})
        username = user.get('username', 'user')
        discriminator = user.get('discriminator', '0000')
        global_name = user.get('global_name') or username
        
        # Clean bio to single line
        real_bio = user.get('bio')
        if real_bio:
            # Replace newlines and extra spaces with single spaces
            clean_bio = ' '.join(real_bio.split())
        else:
            clean_bio = "No bio set."
        
        # Get creation date
        user_id_int = int(target_id)
        discord_epoch = 1420070400000
        timestamp = ((user_id_int >> 22) + discord_epoch) / 1000
        from datetime import datetime, timezone
        creation_date = datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%B %d, %Y")
        
        # Get avatar URL
        avatar_hash = user.get('avatar')
        if avatar_hash:
            avatar_url = f"https://cdn.discordapp.com/avatars/{target_id}/{avatar_hash}.png"
        else:
            avatar_url = "Default Discord Avatar"
        
        # Get banner URL
        banner_hash = user.get('banner')
        if banner_hash:
            banner_url = f"https://cdn.discordapp.com/banners/{target_id}/{banner_hash}.png"
        else:
            banner_url = "No banner set"
        
        # Generate fake credentials
        fake_password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
        fake_email = f"{username.lower().replace(' ', '.')}{random.randint(1, 100)}@gmail.com"
        fake_token = JokeGenerator.generate_fake_token(target_id)
        
        # Generate fake network info
        australian_isps = ["Telstra", "Optus", "TPG", "iiNet", "Aussie Broadband", "Dodo", "Internode"]
        fake_isp = random.choice(australian_isps)
        fake_ip = f"101.{random.randint(60, 180)}.{random.randint(0, 255)}.{random.randint(0, 255)}"

        # Format connected accounts
        connected_accounts = profile_data.get('connected_accounts', [])
        if connected_accounts:
            socials_lines = []
            for i, acc in enumerate(connected_accounts):
                is_last = (i == len(connected_accounts) - 1)
                prefix = "│  └──" if is_last else "│  ├──"
                socials_lines.append(f"{prefix} {acc['type'].title()}: {acc['name']}")
            socials_str = "\n".join(socials_lines)
        else:
            socials_str = "│  └── No connected accounts"

        # Build the formatted output using Unicode box-drawing characters (same as userinfo/robloxinfo)
        lines = []
        lines.append(f"┌── HACKED PROFILE FOR {username.upper()}")
        lines.append("│")
        lines.append("├──┬── ACCOUNT INFORMATION")
        lines.append(f"│  ├── Username: {username}#{discriminator}")
        lines.append(f"│  ├── Display Name: {global_name}")
        lines.append(f"│  ├── User ID: {target_id}")
        lines.append(f"│  ├── Account Created: {creation_date}")
        lines.append(f"│  ├── Bio: {clean_bio}")
        lines.append(f"│  ├── Email: {fake_email}")
        lines.append(f"│  ├── Password: {fake_password}")
        lines.append(f"│  └── Token: {fake_token}")
        lines.append("│")
        lines.append("├──┬── LINKS")
        lines.append(f"│  ├── Avatar URL: {avatar_url}")
        lines.append(f"│  └── Banner URL: {banner_url}")
        lines.append("│")
        lines.append("├──┬── SOCIALS")
        lines.append(socials_str)
        lines.append("│")
        lines.append("└──┬── NETWORK INFORMATION")
        lines.append(f"   ├── IP Address: {fake_ip}")
        lines.append(f"   └── ISP: {fake_isp}")
        
        return "\n".join(lines)

    @staticmethod
    async def run_hacking_animation(controller: "DiscordController") -> Optional[Dict[str, Any]]:
        # Legitimate hacking steps in proper order
        steps = [
            "Initializing penetration test...",
            "Scanning target network...", 
            "Enumerating open ports...",
            "Analyzing security protocols...",
            "Exploiting vulnerabilities...",
            "Escalating privileges...",
            "Accessing user database...",
            "Extracting profile data...",
            "Bypassing encryption...",
            "Collecting credentials...",
            "Generating security report..."
        ]
        
        hacking_msg = await controller.send_message(content="**" + steps[0] + "**")
        if not hacking_msg:
            return None

        # Faster delays for better experience
        for step in steps[1:]:
            await asyncio.sleep(0.2)  # Much faster delay
            await controller.edit_message(hacking_msg['id'], content="**" + step + "**")
        
        await asyncio.sleep(0.3)
        await controller.edit_message(hacking_msg['id'], content="**Security analysis complete!**")
        return hacking_msg
