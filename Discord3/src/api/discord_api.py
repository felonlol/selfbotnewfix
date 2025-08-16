"""
This module contains functions for interacting with the Discord API.
"""
import aiohttp
from typing import Dict, Any, Union
from src.utils.system import log_crash

async def get_user_info(user_id: str, session: aiohttp.ClientSession) -> Union[Dict[str, Any], str]:
    """
    Fetches raw profile data for a given user ID with robust error handling.
    Returns a dictionary on success, or an error string on failure.
    """
    if not user_id or not user_id.isdigit():
        return f"Invalid User ID provided: `{user_id}`. An ID must be a sequence of numbers."
    
    try:
        url = f"https://discord.com/api/v9/users/{user_id}/profile"
        async with session.get(url) as res:
            if res.status != 200:
                try:
                    error_data = await res.json()
                    message = error_data.get('message', 'An unknown error occurred.')
                    return f"Could not fetch user info for ID `{user_id}`. Status: {res.status} - {message}"
                except Exception:
                    return f"Could not fetch user info for ID `{user_id}`. Status: {res.status}"
            
            data = await res.json()
            
            if 'user' not in data or 'id' not in data.get('user', {}):
                return f"Received an unexpected or malformed response from Discord for ID `{user_id}`."
            
            return data
            
    except aiohttp.ClientError as e:
        return f"A network error occurred while fetching user info: {e}"
    except Exception as e:
        log_crash(e)
        return f"An unexpected local error occurred while fetching user info: {e}"

async def get_user_avatar(user_id: str, session: aiohttp.ClientSession) -> Union[str, str]:
    """
    Fetches the avatar URL for a given user ID.
    Returns the avatar URL on success, or an error string on failure.
    """
    if not user_id or not user_id.isdigit():
        return f"Invalid User ID provided: `{user_id}`. An ID must be a sequence of numbers."
    
    try:
        url = f"https://discord.com/api/v9/users/{user_id}"
        async with session.get(url) as res:
            if res.status != 200:
                try:
                    error_data = await res.json()
                    message = error_data.get('message', 'An unknown error occurred.')
                    return f"Could not fetch user info for ID `{user_id}`. Status: {res.status} - {message}"
                except Exception:
                    return f"Could not fetch user info for ID `{user_id}`. Status: {res.status}"
            
            data = await res.json()
            
            if 'id' not in data:
                return f"Received an unexpected or malformed response from Discord for ID `{user_id}`."
            
            # Get avatar hash and construct URL
            avatar_hash = data.get('avatar')
            if avatar_hash:
                # Check if it's animated (starts with 'a_')
                if avatar_hash.startswith('a_'):
                    avatar_url = f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.gif"
                else:
                    avatar_url = f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.png"
            else:
                # Default avatar based on discriminator or user ID
                discriminator = data.get('discriminator', '0')
                if discriminator == '0':
                    # New username system
                    default_avatar_id = (int(user_id) >> 22) % 6
                else:
                    # Legacy discriminator system
                    default_avatar_id = int(discriminator) % 5
                avatar_url = f"https://cdn.discordapp.com/embed/avatars/{default_avatar_id}.png"
            
            return avatar_url
            
    except aiohttp.ClientError as e:
        return f"A network error occurred while fetching user avatar: {e}"
    except Exception as e:
        log_crash(e)
        return f"An unexpected local error occurred while fetching user avatar: {e}"
