"""
Server info formatting utilities.
"""
from datetime import datetime, timezone
from typing import Dict, Any, List

def format_verification_level(level: int) -> str:
    """Convert verification level number to description."""
    levels = {
        0: "None",
        1: "Low",
        2: "Medium", 
        3: "High",
        4: "Very High"
    }
    return levels.get(level, "Unknown")

def format_explicit_content_filter(filter_level: int) -> str:
    """Convert explicit content filter level to description."""
    filters = {
        0: "Disabled",
        1: "Members without roles",
        2: "All members"
    }
    return filters.get(filter_level, "Unknown")

def format_mfa_level(mfa_level: int) -> str:
    """Convert MFA level to description."""
    return "Required" if mfa_level == 1 else "Not required"

def format_nsfw_level(nsfw_level: int) -> str:
    """Convert NSFW level to description."""
    levels = {
        0: "Default",
        1: "Explicit",
        2: "Safe",
        3: "Age restricted"
    }
    return levels.get(nsfw_level, "Unknown")

def format_premium_tier(tier: int) -> str:
    """Convert premium tier to description."""
    tiers = {
        0: "No boost",
        1: "Tier 1",
        2: "Tier 2", 
        3: "Tier 3"
    }
    return tiers.get(tier, "Unknown")

def format_features(features: List[str]) -> List[str]:
    """Format server features into readable descriptions."""
    feature_map = {
        "ANIMATED_BANNER": "Animated Banner",
        "ANIMATED_ICON": "Animated Icon",
        "APPLICATION_COMMAND_PERMISSIONS_V2": "App Command Permissions V2",
        "AUTO_MODERATION": "Auto Moderation",
        "BANNER": "Banner",
        "COMMUNITY": "Community Server",
        "CREATOR_MONETIZABLE_PROVISIONAL": "Creator Monetizable (Provisional)",
        "CREATOR_STORE_PAGE": "Creator Store Page",
        "DEVELOPER_SUPPORT_SERVER": "Developer Support Server",
        "DISCOVERABLE": "Discoverable",
        "FEATURABLE": "Featurable",
        "INVITES_DISABLED": "Invites Disabled",
        "INVITE_SPLASH": "Invite Splash",
        "MEMBER_VERIFICATION_GATE_ENABLED": "Member Verification Gate",
        "MORE_STICKERS": "More Stickers",
        "NEWS": "News Channels",
        "PARTNERED": "Partnered",
        "PREVIEW_ENABLED": "Preview Enabled",
        "RAID_ALERTS_DISABLED": "Raid Alerts Disabled",
        "ROLE_ICONS": "Role Icons",
        "ROLE_SUBSCRIPTIONS_AVAILABLE_FOR_PURCHASE": "Role Subscriptions Available",
        "ROLE_SUBSCRIPTIONS_ENABLED": "Role Subscriptions Enabled",
        "TICKETED_EVENTS_ENABLED": "Ticketed Events",
        "VANITY_URL": "Vanity URL",
        "VERIFIED": "Verified",
        "VIP_REGIONS": "VIP Voice Regions",
        "WELCOME_SCREEN_ENABLED": "Welcome Screen"
    }
    
    formatted = []
    for feature in features:
        formatted.append(feature_map.get(feature, feature.replace('_', ' ').title()))
    
    return sorted(formatted)

def format_server_info_to_text(server_data: Dict[str, Any], channels_data: List[Dict[str, Any]], 
                              roles_data: List[Dict[str, Any]], emojis_data: List[Dict[str, Any]], 
                              stickers_data: List[Dict[str, Any]], bans_count: int, 
                              invites_data: List[Dict[str, Any]], members_data: List[Dict[str, Any]]) -> str:
    """Format server info data into a well-structured text format."""
    
    # Basic server info
    name = server_data.get('name', 'Unknown')
    server_id = server_data.get('id', 'Unknown')
    description = server_data.get('description') or "No description set"
    
    # Server creation date
    if server_id != 'Unknown':
        guild_id_int = int(server_id)
        discord_epoch = 1420070400000
        timestamp = ((guild_id_int >> 22) + discord_epoch) / 1000
        creation_date = datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%B %d, %Y at %H:%M UTC")
    else:
        creation_date = "Unknown"
    
    # Owner info
    owner_id = server_data.get('owner_id', 'Unknown')
    
    # Server stats - Use members_data for more accurate count
    if members_data and len(members_data) > 0:
        member_count = len(members_data)
        # Count non-bot members
        human_members = sum(1 for member in members_data if not member.get('user', {}).get('bot', False))
        online_members = human_members  # Approximate since we don't have presence data
    else:
        # Fallback to approximate counts from server data
        member_count = server_data.get('approximate_member_count', 'Unknown')
        online_members = server_data.get('approximate_presence_count', 'Unknown')
    
    max_members = server_data.get('max_members', 'Unknown')
    max_presences = server_data.get('max_presences') or "Unlimited"
    
    # Boost info
    premium_tier = format_premium_tier(server_data.get('premium_tier', 0))
    premium_subscription_count = server_data.get('premium_subscription_count', 0)
    
    # Security settings
    verification_level = format_verification_level(server_data.get('verification_level', 0))
    explicit_content_filter = format_explicit_content_filter(server_data.get('explicit_content_filter', 0))
    mfa_level = format_mfa_level(server_data.get('mfa_level', 0))
    nsfw_level = format_nsfw_level(server_data.get('nsfw_level', 0))
    
    # URLs
    icon_hash = server_data.get('icon')
    icon_url = f"https://cdn.discordapp.com/icons/{server_id}/{icon_hash}.png" if icon_hash else "No icon set"
    
    banner_hash = server_data.get('banner')
    banner_url = f"https://cdn.discordapp.com/banners/{server_id}/{banner_hash}.png" if banner_hash else "No banner set"
    
    splash_hash = server_data.get('splash')
    splash_url = f"https://cdn.discordapp.com/splashes/{server_id}/{splash_hash}.png" if splash_hash else "No splash set"
    
    discovery_splash_hash = server_data.get('discovery_splash')
    discovery_splash_url = f"https://cdn.discordapp.com/discovery-splashes/{server_id}/{discovery_splash_hash}.png" if discovery_splash_hash else "No discovery splash"
    
    vanity_url = server_data.get('vanity_url_code')
    vanity_url_str = f"https://discord.gg/{vanity_url}" if vanity_url else "No vanity URL"
    
    # Channel breakdown
    text_channels = [ch for ch in channels_data if ch.get('type') == 0]
    voice_channels = [ch for ch in channels_data if ch.get('type') == 2]
    category_channels = [ch for ch in channels_data if ch.get('type') == 4]
    news_channels = [ch for ch in channels_data if ch.get('type') == 5]
    store_channels = [ch for ch in channels_data if ch.get('type') == 6]
    thread_channels = [ch for ch in channels_data if ch.get('type') in [10, 11, 12]]
    stage_channels = [ch for ch in channels_data if ch.get('type') == 13]
    forum_channels = [ch for ch in channels_data if ch.get('type') == 15]
    
    # Features
    features = format_features(server_data.get('features', []))
    if features:
        if len(features) <= 3:
            features_str = "│  └── " + ", ".join(features)
        else:
            features_lines = []
            for i, feature in enumerate(features):
                is_last = (i == len(features) - 1)
                prefix = "│  └──" if is_last else "│  ├──"
                features_lines.append(f"{prefix} {feature}")
            features_str = "\n".join(features_lines)
    else:
        features_str = "│  └── None"
    
    # Roles (top 10 by position)
    top_roles = sorted([role for role in roles_data if role.get('name') != '@everyone'], 
                      key=lambda x: x.get('position', 0), reverse=True)[:10]
    if top_roles:
        roles_lines = []
        for i, role in enumerate(top_roles):
            is_last = (i == len(top_roles) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            role_name = role.get('name', 'Unknown')
            roles_lines.append(f"{prefix} {role_name}")
        roles_str = "\n".join(roles_lines)
    else:
        roles_str = "│  └── No roles found"
    
    # Emojis (show all)
    if emojis_data:
        emoji_lines = []
        for i, emoji in enumerate(emojis_data):
            is_last = (i == len(emojis_data) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            emoji_name = emoji.get('name', 'Unknown')
            animated = " (Animated)" if emoji.get('animated') else ""
            emoji_lines.append(f"{prefix} :{emoji_name}:{animated}")
        emojis_str = "\n".join(emoji_lines)
    else:
        emojis_str = "│  └── No custom emojis"
    
    # Invites (first 5)
    if invites_data:
        invite_lines = []
        display_invites = invites_data[:5]
        for i, invite in enumerate(display_invites):
            is_last = (i == len(display_invites) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            code = invite.get('code', 'Unknown')
            uses = invite.get('uses', 0)
            max_uses = invite.get('max_uses') or "∞"
            invite_lines.append(f"{prefix} discord.gg/{code} (Uses: {uses}/{max_uses})")
        invites_str = "\n".join(invite_lines)
        if len(invites_data) > 5:
            invites_str += f"\n│  └── ... and {len(invites_data) - 5} more"
    else:
        invites_str = "│  └── No invites found"
    
    # Bots detection
    if members_data and len(members_data) > 0:
        bots = [member for member in members_data if member.get('user', {}).get('bot', False)]
        if bots:
            bot_lines = []
            for i, bot in enumerate(bots):
                is_last = (i == len(bots) - 1)
                prefix = "│  └──" if is_last else "│  ├──"
                bot_name = bot.get('user', {}).get('username', 'Unknown Bot')
                bot_lines.append(f"{prefix} {bot_name}")
            bots_str = "\n".join(bot_lines)
        else:
            bots_str = "│  └── No bots found"
    else:
        # If we can't get member data, try to detect common bots from other data
        # Check if we can find any bot-related information in roles or other data
        common_bots = []
        if roles_data:
            # Look for roles that might indicate bots
            bot_indicators = ['bot', 'dyno', 'mee6', 'carl', 'ticket', 'music', 'server stats']
            for role in roles_data:
                role_name_lower = role.get('name', '').lower()
                if any(indicator in role_name_lower for indicator in bot_indicators):
                    # This suggests there might be bots, but we can't list them
                    common_bots.append(f"│  └── Possible bots detected (role: {role.get('name', 'Unknown')})")
                    break
        
        if common_bots:
            bots_str = "\n".join(common_bots)
        else:
            bots_str = "│  └── Cannot access member list (no permissions)"
    
    # Build the formatted output
    lines = []
    lines.append(f"┌── DISCORD SERVER: {name.upper()}")
    lines.append("│")
    lines.append("├──┬── BASIC INFORMATION")
    lines.append(f"│  ├── Name: {name}")
    lines.append(f"│  ├── Server ID: {server_id}")
    lines.append(f"│  ├── Owner ID: {owner_id}")
    lines.append(f"│  ├── Created: {creation_date}")
    lines.append(f"│  └── Description: {description}")
    lines.append("│")
    lines.append("├──┬── MEMBER STATISTICS")
    lines.append(f"│  ├── Total Members: {member_count}")
    lines.append(f"│  ├── Online Members: {online_members}")
    lines.append(f"│  ├── Max Members: {max_members}")
    lines.append(f"│  └── Max Presences: {max_presences}")
    lines.append("│")
    lines.append("├──┬── BOOST INFORMATION")
    lines.append(f"│  ├── Boost Tier: {premium_tier}")
    lines.append(f"│  └── Boost Count: {premium_subscription_count}")
    lines.append("│")
    lines.append("├──┬── SECURITY SETTINGS")
    lines.append(f"│  ├── Verification Level: {verification_level}")
    lines.append(f"│  ├── Content Filter: {explicit_content_filter}")
    lines.append(f"│  ├── 2FA Requirement: {mfa_level}")
    lines.append(f"│  ├── NSFW Level: {nsfw_level}")
    lines.append(f"│  └── Total Bans: {bans_count}")
    lines.append("│")
    lines.append("├──┬── CHANNEL BREAKDOWN")
    lines.append(f"│  ├── Text Channels: {len(text_channels)}")
    lines.append(f"│  ├── Voice Channels: {len(voice_channels)}")
    lines.append(f"│  ├── Categories: {len(category_channels)}")
    lines.append(f"│  ├── News Channels: {len(news_channels)}")
    lines.append(f"│  ├── Store Channels: {len(store_channels)}")
    lines.append(f"│  ├── Thread Channels: {len(thread_channels)}")
    lines.append(f"│  ├── Stage Channels: {len(stage_channels)}")
    lines.append(f"│  ├── Forum Channels: {len(forum_channels)}")
    lines.append(f"│  └── Total Channels: {len(channels_data)}")
    lines.append("│")
    lines.append("├──┬── SERVER FEATURES")
    lines.append(features_str)
    lines.append("│")
    lines.append("├──┬── TOP ROLES")
    lines.append(f"│  ├── Total Roles: {len(roles_data)}")
    lines.append(roles_str)
    lines.append("│")
    lines.append("├──┬── CUSTOM EMOJIS")
    lines.append(f"│  ├── Total Emojis: {len(emojis_data)}")
    lines.append(emojis_str)
    lines.append("│")
    lines.append("├──┬── STICKERS")
    lines.append(f"│  └── Total Stickers: {len(stickers_data)}")
    lines.append("│")
    lines.append("├──┬── ACTIVE INVITES")
    lines.append(f"│  ├── Total Invites: {len(invites_data)}")
    lines.append(invites_str)
    lines.append("│")
    lines.append("├──┬── BOTS")
    if members_data and len(members_data) > 0:
        bots_count = len([member for member in members_data if member.get('user', {}).get('bot', False)])
        lines.append(f"│  ├── Total Bots: {bots_count}")
    else:
        lines.append("│  ├── Total Bots: Unknown (no member access)")
    lines.append(bots_str)
    lines.append("│")
    lines.append("└──┬── MEDIA LINKS")
    lines.append(f"   ├── Icon: {icon_url}")
    lines.append(f"   ├── Banner: {banner_url}")
    lines.append(f"   ├── Splash: {splash_url}")
    lines.append(f"   ├── Discovery Splash: {discovery_splash_url}")
    lines.append(f"   └── Vanity URL: {vanity_url_str}")
    
    return "\n".join(lines)
