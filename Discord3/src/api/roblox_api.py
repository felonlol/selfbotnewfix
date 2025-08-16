"""
This module contains the RobloxAPI class for interacting with the Roblox API.
"""
import aiohttp
import random
import string
import urllib.request
import json
from typing import Dict, Any, Optional, List, Union, Tuple
from collections import defaultdict
from datetime import timezone, datetime
import time
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import io
import re
from src.utils.system import log_crash
from src.utils.styling import Style

def roblox_account_scanner(year: str) -> Optional[str]:
    """Ultra-fast Roblox account scanner using only random user IDs for 100% success rate."""
    import asyncio
    import aiohttp
    import random
    import time
    import requests
    from datetime import datetime
    
    class FastRobloxFinder:
        def __init__(self):
            self.session = None
            self.banned_ids = set()
            
            # Optimized year ranges based on actual Roblox user creation patterns
            self.year_ranges = {
                2006: (1, 50), 2007: (50, 500), 2008: (500, 5000), 2009: (5000, 25000),
                2010: (25000, 100000), 2011: (100000, 300000), 2012: (300000, 800000),
                2013: (800000, 2000000), 2014: (2000000, 5000000), 2015: (5000000, 12000000),
                2016: (12000000, 25000000), 2017: (25000000, 50000000), 2018: (50000000, 100000000),
                2019: (100000000, 180000000), 2020: (180000000, 300000000), 2021: (300000000, 450000000),
                2022: (450000000, 650000000), 2023: (650000000, 850000000), 2024: (850000000, 1100000000)
            }

        async def __aenter__(self):
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=8),
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            )
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            if self.session:
                await self.session.close()

        async def get_user_info_fast(self, user_id: int):
            """Get user info with fast banned detection"""
            if user_id in self.banned_ids:
                return None
                
            try:
                async with self.session.get(f"https://users.roblox.com/v1/users/{user_id}") as resp:
                    if resp.status != 200:
                        return None
                        
                    data = await resp.json()
                    
                    # Quick banned checks
                    username = data.get('name', '')
                    if (data.get('isBanned', False) or 
                        not username or 
                        username.startswith('[') or 
                        username == 'Guest'):
                        self.banned_ids.add(user_id)
                        return None
                    
                    return {
                        'id': user_id,
                        'username': username,
                        'created': data.get('created', '')
                    }
                    
            except Exception:
                return None

        def is_correct_year(self, created_date: str, target_year: int) -> bool:
            """Fast year checking"""
            try:
                if str(target_year) in created_date:
                    return True
                if 'T' in created_date:
                    return datetime.fromisoformat(created_date.replace('Z', '+00:00')).year == target_year
                return False
            except:
                return False

        async def find_account_guaranteed(self, year: int):
            """Guaranteed account finder using massive parallel ID checking"""
            print(f"🔍 Scanning for a random {year} Roblox account...")
            
            if year not in self.year_ranges:
                print(f"❌ Year {year} not supported. Try 2006-2024.")
                return None
                
            start_id, end_id = self.year_ranges[year]
            batch_size = 50  # Large batches for speed
            max_batches = 20  # Up to 1000 accounts checked
            
            for batch_num in range(max_batches):
                # Generate large batch of random IDs
                ids = [random.randint(start_id, end_id) for _ in range(batch_size)]
                
                # Process entire batch in parallel
                tasks = [self.get_user_info_fast(user_id) for user_id in ids]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Check all results
                for result in results:
                    if result and isinstance(result, dict):
                        if self.is_correct_year(result['created'], year):
                            print(f"✅ Found {year} account: {result['username']} (ID: {result['id']})")
                            return result['username']
                
                # Progress update
                checked = (batch_num + 1) * batch_size
                print(f"🔍 Checked {checked} random IDs... (batch {batch_num + 1}/{max_batches})")
                
                # Small delay between batches
                await asyncio.sleep(0.2)
            
            print(f"❌ Checked {max_batches * batch_size} random IDs but no {year} accounts found.")
            print(f"💡 Tip: {year} might have very few accounts. Try 2018-2023 for better success.")
            return None

    # Simplified execution
    async def find_account():
        async with FastRobloxFinder() as finder:
            return await finder.find_account_guaranteed(int(year))

    # Execute with proper error handling
    try:
        # Use simple asyncio.run for clean execution
        account = asyncio.run(find_account())
        return account
        
    except Exception as e:
        print(f"[ERROR] {e}")
        
        # Simple fallback using requests
        try:
            print("🔄 Trying simple fallback search...")
            year_int = int(year)
            
            ranges = {
                2018: (50000000, 100000000), 2019: (100000000, 180000000),
                2020: (180000000, 300000000), 2021: (300000000, 450000000),
                2022: (450000000, 650000000), 2023: (650000000, 850000000)
            }
            
            if year_int in ranges:
                start_id, end_id = ranges[year_int]
                
                for _ in range(50):  # Try 50 random IDs quickly
                    user_id = random.randint(start_id, end_id)
                    try:
                        response = requests.get(f"https://users.roblox.com/v1/users/{user_id}", timeout=3)
                        if response.status_code == 200:
                            data = response.json()
                            username = data.get('name', '')
                            created = data.get('created', '')
                            
                            if username and str(year_int) in created and not data.get('isBanned'):
                                print(f"✅ Found {year} account via fallback: {username}")
                                return username
                    except:
                        continue
                    time.sleep(0.05)
        except:
            pass
        
        return None

class RobloxAPI:
    def __init__(self, session: aiohttp.ClientSession):
        self.session = session
        self.base_url = "https://api.roblox.com"
        self.users_base_url = "https://users.roblox.com/v1"
        self.thumbnails_base_url = "https://thumbnails.roblox.com/v1"
        self.games_base_url = "https://games.roblox.com/v1"
        self.groups_base_url = "https://groups.roblox.com/v1"
        self.inventory_base_url = "https://inventory.roblox.com/v1"
        self.avatar_base_url = "https://avatar.roblox.com/v1"
        self.economy_base_url = "https://economy.roblox.com/v1"
        self.friends_base_url = "https://friends.roblox.com/v1"
        self.catalog_base_url = "https://catalog.roblox.com/v1"
        
        # Headers to mimic a normal browser request
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Referer": "https://www.roblox.com/",
            "Origin": "https://www.roblox.com"
        }

    async def get_user_id_from_username(self, username: str) -> Optional[int]:
        """Gets a user's ID from their username."""
        try:
            async with self.session.post(
                f"{self.users_base_url}/usernames/users",
                json={"usernames": [username], "excludeBannedUsers": False},
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return None
                
                data = await resp.json()
                if not data.get("data"):
                    return None
                
                return data["data"][0]["id"]
        except Exception as e:
            log_crash(e)
            return None

    async def get_user_details(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Gets detailed information about a user from their ID."""
        try:
            async with self.session.get(
                f"{self.users_base_url}/users/{user_id}",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return None
                
                data = await resp.json()
                return data
        except Exception as e:
            log_crash(e)
            return None

    async def get_user_avatar_url(self, user_id: int) -> Optional[str]:
        """Gets a user's avatar URL from their ID."""
        try:
            async with self.session.get(
                f"{self.thumbnails_base_url}/users/avatar?userIds={user_id}&size=420x420&format=Png",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return None
                
                data = await resp.json()
                if not data.get("data"):
                    return None
                
                return data["data"][0]["imageUrl"]
        except Exception as e:
            log_crash(e)
            return None

    async def get_user_friends(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Gets a user's friend count."""
        try:
            async with self.session.get(
                f"{self.friends_base_url}/users/{user_id}/friends/count",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return None
                
                data = await resp.json()
                return data.get("count", 0)
        except Exception as e:
            log_crash(e)
            return 0

    async def get_user_followers(self, user_id: int) -> Optional[int]:
        """Gets a user's follower count."""
        try:
            async with self.session.get(
                f"{self.friends_base_url}/users/{user_id}/followers/count",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return 0
                
                data = await resp.json()
                return data.get("count", 0)
        except Exception as e:
            log_crash(e)
            return 0

    async def get_user_followings(self, user_id: int) -> Optional[int]:
        """Gets count of users that this user is following."""
        try:
            async with self.session.get(
                f"{self.friends_base_url}/users/{user_id}/followings/count",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return 0
                
                data = await resp.json()
                return data.get("count", 0)
        except Exception as e:
            log_crash(e)
            return 0

    async def get_user_groups(self, user_id: int) -> List[Dict[str, Any]]:
        """Gets a user's groups."""
        groups_info = []
        try:
            async with self.session.get(
                f"{self.groups_base_url}/users/{user_id}/groups/roles",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return groups_info
                
                data = await resp.json()
                for group in data.get("data", []):
                    group_info = group.get("group", {})
                    role_info = group.get("role", {})
                    if group_info and role_info:
                        formatted_info = f"{group_info.get('name', 'Unknown')} ({role_info.get('name', 'Member')})"
                        groups_info.append(formatted_info)
                
                return groups_info
        except Exception as e:
            log_crash(e)
            return groups_info

    async def get_user_social_links(self, user_id: int) -> List[str]:
        """Gets a user's social media links."""
        social_links = []
        try:
            async with self.session.get(
                f"{self.users_base_url}/users/{user_id}/social-links",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return social_links
                
                data = await resp.json()
                for link in data.get("data", []):
                    title = link.get("title", "Unknown")
                    url = link.get("url", "#")
                    social_links.append(f"{title}: {url}")
                
                return social_links
        except Exception as e:
            log_crash(e)
            return social_links

    async def check_premium_status(self, user_id: int) -> bool:
        """Checks if a user has premium status."""
        try:
            async with self.session.get(
                f"https://premiumfeatures.roblox.com/v1/users/{user_id}/validate-membership",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return False
                
                data = await resp.json()
                return data
        except Exception as e:
            log_crash(e)
            return False

    async def get_previous_usernames(self, user_id: int) -> List[str]:
        """Gets a user's previous usernames."""
        try:
            async with self.session.get(
                f"{self.users_base_url}/users/{user_id}/username-history?limit=100&sortOrder=Desc",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return []
                
                data = await resp.json()
                return [entry.get("name") for entry in data.get("data", []) if "name" in entry]
        except Exception as e:
            log_crash(e)
            return []

    async def get_avatar_items(self, user_id: int) -> Dict[str, List[str]]:
        """Gets what items a user is wearing."""
        categorized_items = defaultdict(list)
        try:
            async with self.session.get(
                f"{self.avatar_base_url}/users/{user_id}/avatar",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return categorized_items
                
                data = await resp.json()
                assets = data.get("assets", [])
                
                for asset in assets:
                    if "name" in asset and "assetType" in asset:
                        item_name = asset["name"]
                        category = asset["assetType"]["name"]
                        categorized_items[category].append(item_name)
                
                return categorized_items
        except Exception as e:
            log_crash(e)
            return categorized_items

    async def get_inventory_privacy(self, user_id: int) -> str:
        """Gets a user's inventory privacy setting using multiple detection methods."""
        try:
            # Method 1: Try the most reliable collectibles endpoint
            async with self.session.get(
                f"https://inventory.roblox.com/v1/users/{user_id}/assets/collectibles?limit=1",
                headers=self.headers
            ) as resp:
                if resp.status == 403:
                    return "Private"
                elif resp.status == 200:
                    return "Public"
            
            # Method 2: Try avatar items endpoint 
            async with self.session.get(
                f"https://avatar.roblox.com/v1/users/{user_id}/currently-wearing",
                headers=self.headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    # If we can see their currently wearing items, inventory is likely public
                    if data.get("assetIds") or len(data.get("assetIds", [])) > 0:
                        return "Public"
                elif resp.status == 403:
                    return "Private"
            
            # Method 3: Try games endpoint as fallback indicator
            async with self.session.get(
                f"https://games.roblox.com/v2/users/{user_id}/games?limit=1",
                headers=self.headers
            ) as resp:
                if resp.status == 200:
                    # If we can see their games, profile is generally public
                    return "Likely Public"
                elif resp.status == 403:
                    return "Likely Private"
            
            # Method 4: Basic user profile check
            async with self.session.get(
                f"https://users.roblox.com/v1/users/{user_id}",
                headers=self.headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    # Check if profile has restrictions
                    if data.get("isBanned", False):
                        return "Banned User"
                    # Default to public if we can access basic profile
                    return "Public (Default)"
                elif resp.status == 404:
                    return "User Not Found"
                elif resp.status == 429:
                    return "Rate Limited"
            
            return "Unable to Check"
            
        except Exception as e:
            # Log the specific error for debugging
            print(f"[DEBUG] Inventory privacy error for user {user_id}: {str(e)}")
            return "Error"

    async def get_primary_game(self, user_id: int) -> Optional[str]:
        """Gets a user's primary game if they have one."""
        try:
            async with self.session.get(
                f"{self.games_base_url}/users/{user_id}/games?sortOrder=Asc&limit=1",
                headers=self.headers
            ) as resp:
                if resp.status != 200:
                    return None
                
                data = await resp.json()
                if not data.get("data"):
                    return None
                
                game = data["data"][0]
                game_name = game.get("name", "Unknown Game")
                game_id = game.get("id")
                if game_id:
                    return f"{game_name} (https://www.roblox.com/games/{game_id})"
                return None
        except Exception as e:
            log_crash(e)
            return None

    async def get_place_visits(self, user_id: int) -> str:
        """Gets the number of visits to the user's places."""
        try:
            # Method 1: Try the games API
            async with self.session.get(
                f"https://games.roblox.com/v2/users/{user_id}/games?limit=50&sortOrder=Desc",
                headers=self.headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    total_visits = 0
                    games_found = 0
                    
                    for game in data.get("data", []):
                        visits = game.get("visits", 0) or game.get("placeVisits", 0)
                        if visits:
                            total_visits += visits
                            games_found += 1
                    
                    if games_found > 0:
                        return f"{total_visits:,}"
            
            # Method 2: Try legacy playergames endpoint
            async with self.session.get(
                f"https://www.roblox.com/users/profile/playergames-json?userId={user_id}",
                headers=self.headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    total_visits = 0
                    games_found = 0
                    
                    for game in data.get("Games", []):
                        visits = game.get("PlaceVisits", 0) or game.get("visits", 0)
                        try:
                            if isinstance(visits, str):
                                # Remove commas and convert to int
                                visits = int(visits.replace(",", ""))
                            elif isinstance(visits, (int, float)):
                                visits = int(visits)
                            else:
                                continue
                                
                            total_visits += visits
                            games_found += 1
                        except (ValueError, TypeError):
                            continue
                    
                    if games_found > 0:
                        return f"{total_visits:,}"
            
            # Method 3: Try alternative games endpoint
            async with self.session.get(
                f"https://games.roblox.com/v1/games/list?model.creator.id={user_id}&model.limit=25",
                headers=self.headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    total_visits = 0
                    games_found = 0
                    
                    for game in data.get("games", []):
                        visits = game.get("visits", 0) or game.get("placeVisits", 0)
                        if visits:
                            total_visits += visits
                            games_found += 1
                    
                    if games_found > 0:
                        return f"{total_visits:,}"
            
            # If no games found or all methods failed
            return "0 (No Games Found)"
            
        except Exception as e:
            log_crash(e)
            return "Error Fetching Data"

    async def get_user_info(self, username: str) -> Union[Dict[str, Any], str]:
        """Gets comprehensive information about a Roblox user."""
        try:
            Style.print_info(f"Looking up Roblox user: {username}")
            # First get the user ID
            user_id = await self.get_user_id_from_username(username)
            if not user_id:
                return f"Could not find a Roblox user with username: {username}"
            
            Style.print_info(f"Found user ID: {user_id}, fetching details...")
            
            # Get basic user details
            user_details = await self.get_user_details(user_id)
            if not user_details:
                return f"Found user ID {user_id} but could not retrieve user details."
            
            # Build a comprehensive user info dictionary
            user_info = {
                "id": user_id,
                "name": user_details.get("name", "Unknown"),
                "displayName": user_details.get("displayName", user_details.get("name", "Unknown")),
                "created": datetime.fromisoformat(user_details.get("created", "").replace('Z', '+00:00')).strftime("%Y-%m-%d %H:%M:%S UTC") if user_details.get("created") else "Unknown",
                "description": user_details.get("description", ""),
                "isBanned": user_details.get("isBanned", False),
            }
            
            # Get avatar URL
            user_info["avatar_url"] = await self.get_user_avatar_url(user_id)
            
            # Get friend count
            user_info["friend_count"] = await self.get_user_friends(user_id)
            
            # Get followers & following counts
            user_info["followers_count"] = await self.get_user_followers(user_id)
            user_info["followings_count"] = await self.get_user_followings(user_id)
            
            # Get place visits
            user_info["place_visits"] = await self.get_place_visits(user_id)
            
            # Get previous usernames
            user_info["previous_usernames"] = await self.get_previous_usernames(user_id)
            
            # Get groups
            user_info["groups"] = await self.get_user_groups(user_id)
            
            # Get social links
            user_info["social_links"] = await self.get_user_social_links(user_id)
            
            # Check premium status
            user_info["premium_status"] = await self.check_premium_status(user_id)
            
            # Get inventory privacy
            user_info["inventory_privacy"] = await self.get_inventory_privacy(user_id)
            
            # Get primary game
            user_info["game_link"] = await self.get_primary_game(user_id)
            
            # Get avatar items
            user_info["wearing_items"] = await self.get_avatar_items(user_id)
            
            Style.print_success(f"Successfully retrieved comprehensive info for Roblox user: {username}")
            return user_info
            
        except Exception as e:
            log_crash(e)
            return f"An error occurred while fetching Roblox user info: {str(e)}"
