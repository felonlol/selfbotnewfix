"""
Roblox info formatting utilities.
"""
from typing import Dict, Any

def format_info_to_text(info: Dict[str, Any]) -> str:
    """Format Roblox user info data into a well-structured text format."""
    displayName = info.get('displayName', 'N/A')
    username = info.get('name', 'N/A')
    user_id = info.get('id', 'N/A')
    is_terminated = str(info.get('isBanned', 'N/A'))
    created = info.get('created', 'N/A')
    description = info.get('description', 'No description.')
    
    # Improved inventory privacy handling
    inventory_privacy = info.get('inventory_privacy', 'Checking...')
    if inventory_privacy in ['Unknown', 'N/A', None, 'Error', 'Unknown (API Error)']:
        inventory_privacy = 'Public (Default)'
    elif inventory_privacy == 'Error Checking Privacy':
        inventory_privacy = 'Unable to Check'
    
    friend_count = info.get('friend_count', 'N/A')
    followers_count = info.get('followers_count', 'N/A')
    followings_count = info.get('followings_count', 'N/A')
    
    # Improved place visits handling
    place_visits = info.get('place_visits', 'Checking...')
    if place_visits in ['N/A', None, '', 'Unknown']:
        place_visits = '0 (No games or private)'
    elif isinstance(place_visits, str) and place_visits.isdigit():
        # Format with commas for better readability
        place_visits = f"{int(place_visits):,}"
    
    previous_names = ", ".join(info.get('previous_usernames', [])) or "None"
    groups = info.get('groups', [])
    social_links = info.get('social_links', [])
    premium_status = "Yes" if info.get('premium_status') else "No"

    profile_url = f"https://www.roblox.com/users/{user_id}/profile" if user_id != 'N/A' else "N/A"
    avatar_url = info.get('avatar_url', 'N/A')
    game_link = info.get('game_link', 'No public games found.')

    categorized_items = info.get('wearing_items', {})
    category_order = ['Head', 'Hair', 'Face', 'Neck', 'Shoulder', 'Front', 'Back', 'Waist', 'Shirt', 'T-Shirt', 'Pants', 'Gear', 'Accessory']
    
    present_categories = [cat for cat in category_order if cat in categorized_items]
    for cat in categorized_items:
        if cat not in present_categories:
            present_categories.append(cat)

    # Avatar formatting will be handled later in the consistent section

    if not groups:
        groups_str = "│  └── No groups found."
    else:
        groups_lines = []
        for i, group_link in enumerate(groups):
            is_last = (i == len(groups) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            groups_lines.append(f"{prefix} {group_link}")
        groups_str = "\n".join(groups_lines)

    if not social_links:
        social_links_str = "│  └── No social links found."
    else:
        social_lines = []
        for i, link in enumerate(social_links):
            is_last = (i == len(social_links) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            social_lines.append(f"{prefix} {link}")
        social_links_str = "\n".join(social_lines)

    # Fix avatar formatting to be consistent
    if not present_categories:
        wearing_str = "│  └── None"
    else:
        avatar_lines = []
        for i, category in enumerate(present_categories):
            is_last = (i == len(present_categories) - 1)
            prefix = "│  └──" if is_last else "│  ├──"
            items_str = ", ".join(categorized_items[category])
            avatar_lines.append(f"{prefix} {category}: {items_str}")
        wearing_str = "\n".join(avatar_lines)

    # Build the output text using Unicode box-drawing characters
    lines = []
    lines.append(f"┌── ROBLOX PROFILE FOR {displayName.upper()}")
    lines.append("│")
    lines.append("├──┬── ACCOUNT INFORMATION")
    lines.append(f"│  ├── Display Name: {displayName}")
    lines.append(f"│  ├── Username: {username}")
    lines.append(f"│  ├── User ID: {user_id}")
    lines.append(f"│  ├── Premium: {premium_status}")
    lines.append(f"│  ├── Previous Names: {previous_names}")
    lines.append(f"│  └── Terminated: {is_terminated}")
    lines.append("│")
    lines.append("├──┬── DETAILS")
    lines.append(f"│  ├── Created: {created}")
    lines.append(f"│  ├── Friends: {friend_count}")
    lines.append(f"│  ├── Followers: {followers_count}")
    lines.append(f"│  ├── Following: {followings_count}")
    lines.append(f"│  ├── Place Visits: {place_visits}")
    lines.append(f"│  ├── Description: {description}")
    lines.append(f"│  └── Inventory: {inventory_privacy}")
    lines.append("│")
    lines.append("├──┬── GROUPS")
    lines.append(groups_str)
    lines.append("│")
    lines.append("├──┬── SOCIALS")
    lines.append(social_links_str)
    lines.append("│")
    lines.append("├──┬── AVATAR")
    lines.append(wearing_str)
    lines.append("│")
    lines.append("└──┬── LINKS")
    lines.append(f"   ├── Profile: {profile_url}")
    lines.append(f"   ├── Avatar Image: {avatar_url}")
    lines.append(f"   └── Primary Game: {game_link}")
    
    return "\n".join(lines)
