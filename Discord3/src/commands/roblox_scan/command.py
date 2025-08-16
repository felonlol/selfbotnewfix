"""
This module contains the RobloxScanCommand class.
"""
import asyncio
import aiohttp
import os
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.api.roblox_api import roblox_account_scanner, RobloxAPI
from src.commands.roblox_info.formatter import format_info_to_text
from src.utils.styling import Style

class RobloxScanCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Clear screen and display OSINT banner
        Style.clear_screen()
        Style.display_osint_banner()
        print()  # Add some spacing after banner
        
        if not args:
            await self.controller.send_message("Usage: /roblox <year>\n\nExample: `/roblox 2008` or `/roblox 2009`\n\nSupported years: 2006-2023")
            return
        
        year = args[0]
        
        # Validate year input
        try:
            year_int = int(year)
            if year_int < 2006 or year_int > 2023:
                await self.controller.send_message("⚠️ Please enter a valid year between 2006-2023")
                return
        except ValueError:
            await self.controller.send_message("⚠️ Please enter a valid year (numbers only)")
            return
        
        await self.controller.send_message(f"🔍 Scanning for a random {year} Roblox account...")
        
        loop = asyncio.get_running_loop()
        username = await loop.run_in_executor(None, roblox_account_scanner, year)

        if not username:
            await self.controller.send_message(f"❌ Could not find a {year} account after extensive searching.\n\n💡 **Tip:** Try a different year or try again later. Some years like 2008-2009 have very few active accounts remaining.")
            return

        await self.controller.send_message(f"✅ Found user `{username}` from {year}! Fetching detailed information...")

        async with aiohttp.ClientSession() as roblox_session:
            roblox_api = RobloxAPI(roblox_session)
            info = await roblox_api.get_user_info(username)
        
        if isinstance(info, dict):
            info_text = format_info_to_text(info)
            file_name = f"roblox_info_{info.get('name', 'user')}.txt"
            
            try:
                with open(file_name, "w", encoding="utf-8") as f:
                    f.write(info_text)
                
                # Use the dedicated send_file method
                await self.controller.send_file(file_name, message=f"📋 Roblox user information for `{username}` ({year} account):")
            finally:
                # Add a small delay to ensure file operations are complete
                await asyncio.sleep(0.5)
                if os.path.exists(file_name):
                    os.remove(file_name)
        else:
            await self.controller.send_message(content=info)
