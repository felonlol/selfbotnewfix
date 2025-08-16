"""
User info formatting utilities.
"""
from datetime import datetime, timezone
from typing import Dict, Any, List

def decode_user_flags(flags: int) -> List[str]:
    """Convert user flags integer to a list of badge names."""
    flag_map = {
        1 << 0:  "Discord Employee", 1 << 1:  "Partnered Server Owner",
        1 << 2:  "HypeSquad Events", 1 << 3:  "Bug Hunter Level 1",
        1 << 6:  "HypeSquad Bravery", 1 << 7:  "HypeSquad Brilliance",
        1 << 8:  "HypeSquad Balance", 1 << 9:  "Early Supporter",
        1 << 10: "Team User", 1 << 14: "Bug Hunter Level 2",
        1 << 17: "Early Verified Bot Developer", 1 << 18: "Discord Certified Moderator",
        1 << 22: "Active Developer",
    }
    badges = [name for flag, name in flag_map.items() if (flags & flag) == flag]
    return badges

def get_premium_badges(premium_type: int, premium_since: str) -> List[str]:
    """Get premium-related badges."""
    badges = []
    if premium_type == 1:
        badges.append("Nitro Classic")
    elif premium_type == 2:
        badges.append("Nitro")
    elif premium_type == 3:
        badges.append("Nitro Basic")
    
    if premium_since:
        badges.append("Premium Subscriber")
    
    return badges

def get_profile_colors(user_data: Dict[str, Any], profile_data: Dict[str, Any]) -> tuple:
    """Extract accent and primary colors with hex values."""
    # Try to get accent color from profile data first, then user data
    accent_color = profile_data.get('theme_colors') or user_data.get('accent_color')
    
    if accent_color:
        if isinstance(accent_color, list) and len(accent_color) > 0:
            # Theme colors array - use first color
            color_int = accent_color[0]
        elif isinstance(accent_color, int):
            color_int = accent_color
        else:
            color_int = None
            
        if color_int is not None and color_int != 0:
            accent_hex = f"#{color_int:06X}"
        else:
            # Generate accent color from user ID if no color set
            accent_hex = generate_accent_color_from_user_id(user_data.get('id', ''))
    else:
        # Generate accent color from user ID if no color set
        accent_hex = generate_accent_color_from_user_id(user_data.get('id', ''))
    
    # Primary color - check for theme colors array or primary color field
    primary_color = None
    if isinstance(accent_color, list) and len(accent_color) > 1:
        # If theme colors array has multiple colors, use second as primary
        primary_color = accent_color[1]
    else:
        # Try to get primary color from other fields
        primary_color = profile_data.get('primary_color') or user_data.get('primary_color')
    
    if primary_color and isinstance(primary_color, int) and primary_color != 0:
        primary_hex = f"#{primary_color:06X}"
    else:
        # Generate complementary primary color based on accent color
        primary_hex = generate_primary_color_from_accent(accent_hex)
    
    return accent_hex, primary_hex

def generate_primary_color_from_accent(accent_hex: str) -> str:
    """Generate a complementary primary color from accent color."""
    try:
        # Remove # and convert to RGB
        hex_color = accent_hex.replace('#', '')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        # Create complementary color by shifting hue
        # Convert to HSV-like manipulation for better complementary colors
        max_val = max(r, g, b)
        min_val = min(r, g, b)
        diff = max_val - min_val
        
        # Shift the dominant color to create complementary
        if r == max_val:
            # Red dominant - shift to cyan-ish
            new_r = max(50, min(200, r - 80))
            new_g = max(80, min(220, g + 60))
            new_b = max(80, min(220, b + 60))
        elif g == max_val:
            # Green dominant - shift to magenta-ish
            new_r = max(80, min(220, r + 60))
            new_g = max(50, min(200, g - 80))
            new_b = max(80, min(220, b + 60))
        else:
            # Blue dominant - shift to yellow-ish
            new_r = max(80, min(220, r + 60))
            new_g = max(80, min(220, g + 60))
            new_b = max(50, min(200, b - 80))
        
        return f"#{new_r:02X}{new_g:02X}{new_b:02X}"
        
    except:
        return "#5865F2"  # Discord brand color fallback

def generate_accent_color_from_user_id(user_id: str) -> str:
    """Generate a consistent accent color based on user ID."""
    import hashlib
    
    if not user_id or not str(user_id).isdigit():
        return "#7289DA"  # Discord blurple default
    
    # Create hash from user ID using SHA-256 for better distribution
    try:
        hash_obj = hashlib.sha256(str(user_id).encode('utf-8'))
        hex_digest = hash_obj.hexdigest()
        
        # Use different parts of hash for better color distribution
        r = int(hex_digest[0:2], 16)
        g = int(hex_digest[8:10], 16)  # Skip to different part
        b = int(hex_digest[16:18], 16)  # Skip to different part
        
        # Ensure colors are vibrant and not too dark/light
        r = max(80, min(220, r))
        g = max(80, min(220, g))
        b = max(80, min(220, b))
        
        return f"#{r:02X}{g:02X}{b:02X}"
        
    except Exception:
        return "#7289DA"  # Discord blurple fallback

def get_discord_tags(user_data: Dict[str, Any], profile_data: Dict[str, Any]) -> List[str]:
    """Extract Discord tags/badges from profile including 4-letter server tags."""
    tags = []
    
    # Check for clan/guild tags (4-letter server tags)
    clan = profile_data.get('guild', {})
    if clan:
        # Check for the new 4-letter server tags
        if clan.get('tag'):
            tags.append(f"Server Tag: {clan['tag']}")
        elif clan.get('name'):
            tags.append(f"Clan: {clan['name']}")
    
    # Check for user clan tags
    user_clan = user_data.get('clan')
    if user_clan and user_clan.get('tag'):
        tags.append(f"Clan Tag: {user_clan['tag']}")
    
    return tags

def format_user_info_to_text(data: Dict[str, Any]) -> str:
    """Format user info data into a well-structured text format with cool Unicode symbols."""
    user = data.get('user', {})
    profile = data  # The whole response is the profile data
    
    user_id = user.get('id', 'N/A')
    username = user.get('username', 'N/A')
    discriminator = user.get('discriminator', 'N/A')
    global_name = user.get('global_name') or 'N/A'
    bio = user.get('bio') or "No bio set."
    
    creation_date = 'N/A'
    if str(user_id).isdigit():
        try:
            discord_epoch = 1420070400000
            creation_timestamp = ((int(user_id) >> 22) + discord_epoch) / 1000
            creation_date = datetime.fromtimestamp(creation_timestamp, timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        except (ValueError, TypeError, OSError):
            creation_date = 'Invalid ID Format'
    
    avatar_hash = user.get('avatar')
    avatar_url = f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.png" if avatar_hash else "None"
    banner_hash = user.get('banner')
    banner_url = f"https://cdn.discordapp.com/banners/{user_id}/{banner_hash}.png" if banner_hash else "None"
    
    # Get proper colors with hex values (accent and primary)
    accent_color_str, primary_color_str = get_profile_colors(user, profile)
    
    # Get all badges including premium badges
    public_flags = user.get('public_flags', 0)
    flag_badges = decode_user_flags(public_flags)
    
    premium_type = profile.get('premium_type', 0)
    premium_since = profile.get('premium_since')
    premium_badges = get_premium_badges(premium_type, premium_since)
    
    # Get Discord tags
    discord_tags = get_discord_tags(user, profile)
    
    # Combine all badges (without discord_tags since they're separate now)
    all_badges = flag_badges + premium_badges
    
    # Format badges as inline text
    if not all_badges:
        badges_str = "│  ├── Badges: None"
    else:
        badges_list = ", ".join(all_badges)
        badges_str = f"│  ├── Badges: {badges_list}"

    mutual_guilds = data.get('mutual_guilds', [])
    if not mutual_guilds:
        mutual_servers_str = "│  └── None"
    else:
        server_lines = []
        for i, guild in enumerate(mutual_guilds):
            is_last = (i == len(mutual_guilds) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            server_name = guild.get('id', 'Unknown Server')
            server_lines.append(f"{prefix} Server ID: {server_name}")
        mutual_servers_str = "\n".join(server_lines)

    connected_accounts = data.get('connected_accounts', [])
    # Format connected accounts (socials) with proper Unicode connections
    if not connected_accounts:
        connected_accounts_str = "   └── None"
    else:
        account_lines = []
        for i, acc in enumerate(connected_accounts):
            is_last = (i == len(connected_accounts) - 1)
            prefix = "   └──" if is_last else "   ├──"
            account_lines.append(f"{prefix} {acc['type'].title()}: {acc['name']}")
        connected_accounts_str = "\n".join(account_lines)

    # Build the output text using Unicode box-drawing characters (same style as robloxinfo)
    lines = []
    lines.append(f"┌── DISCORD PROFILE FOR {username.upper()}")
    lines.append("│")
    lines.append("├──┬── ACCOUNT INFORMATION")
    lines.append(f"│  ├── Username: {username}#{discriminator}")
    lines.append(f"│  ├── Display Name: {global_name}")
    lines.append(f"│  ├── User ID: {user_id}")
    lines.append(f"│  └── Account Created: {creation_date}")
    lines.append("│")
    lines.append("├──┬── DETAILS")
    lines.append(f"│  ├── Bio: {bio.replace(chr(10), ' ')}")
    lines.append(f"│  ├── Accent Color: {accent_color_str}")
    lines.append(f"│  ├── Primary Color: {primary_color_str}")
    lines.append(badges_str)
    
    # Format Discord tags properly (each on separate line if multiple)
    if discord_tags:
        if len(discord_tags) == 1:
            lines.append(f"│  └── Discord Tags: {discord_tags[0]}")
        else:
            lines.append("│  └── Discord Tags:")
            for i, tag in enumerate(discord_tags):
                if i == len(discord_tags) - 1:
                    lines.append(f"│     └── {tag}")
                else:
                    lines.append(f"│     ├── {tag}")
    else:
        lines.append("│  └── Discord Tags: None")
    lines.append("│")
    lines.append("├──┬── LINKS")
    lines.append(f"│  ├── Avatar URL: {avatar_url}")
    lines.append(f"│  └── Banner URL: {banner_url}")
    lines.append("│")
    lines.append("├──┬── MUTUAL SERVERS")
    lines.append(mutual_servers_str)
    lines.append("│")
    lines.append("└──┬── SOCIALS")
    lines.append(connected_accounts_str)
    
    return "\n".join(lines)
