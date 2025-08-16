"""
This module contains the RobloxInfoCommand class.
"""
import aiohttp
import asyncio
import os
import re
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.api.roblox_api import RobloxAPI
from src.utils.styling import Style
from src.commands.roblox_info.formatter import format_info_to_text

class RobloxInfoCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Clear screen and display OSINT banner
        Style.clear_screen()
        Style.display_osint_banner()
        print()  # Add some spacing after banner
        
        # Enhanced UX: Always ask for username for fresh scanning
        if args:
            username = ' '.join(args)
        else:
            # Always ask for username - don't use saved target
            # Get username with styled prompt
            prompt_text = "Enter target Roblox Username -> "
            username = Style.print_input_prompt(prompt_text)
            
            if not username.strip():
                Style.print_error("❌ No Username provided. Returning to main menu...")
                await asyncio.sleep(1)
                return
            
            # Clean the input
            username = username.strip()
        
        # Show scanning message for better UX
        Style.print_scanning(f"Gathering intelligence on Roblox user: {username}")
        await self.controller.send_message(f"Fetching info for Roblox user: `{username}`...")

        temp_file_path = None
        try:
            # Create session with proper error handling
            async with aiohttp.ClientSession() as roblox_session:
                roblox_api = RobloxAPI(roblox_session)
                info = await roblox_api.get_user_info(username)
        
            if isinstance(info, dict):
                Style.print_info("Roblox information successfully gathered!")
                
                info_text = format_info_to_text(info)
                username = info.get('name', 'user')
                
                # Create simple txt file
                sanitized_username = re.sub(r'[\\/*?:"<>|]', '', username)
                file_name = f"roblox_info_{sanitized_username}.txt"
                temp_file_path = os.path.join(os.getcwd(), file_name)
                
                with open(temp_file_path, "w", encoding="utf-8") as f:
                    f.write(info_text)
                    f.flush()
                    os.fsync(f.fileno())
                
                # Send the file using the dedicated send_file method
                await self.controller.send_file(temp_file_path)
                # Removed the "Roblox info file sent" message
                
            else:
                Style.print_error("❌ Failed to gather Roblox information")
                await self.controller.send_message(content=f"❌ {info}")
                
        except Exception as e:
            Style.print_error("❌ Failed to gather Roblox information")
            await self.controller.send_message(content=f"❌ Error processing Roblox info: {str(e)}")
            Style.print_error(f"Error in roblox_info_command: {str(e)}")
            
        finally:
            # Clean up the temporary file silently
            if temp_file_path:
                try:
                    # Small delay to ensure file operations are complete
                    await asyncio.sleep(0.5)
                    if os.path.exists(temp_file_path):
                        os.unlink(temp_file_path)
                        # Removed the "Temporary files cleaned up" message
                except Exception:
                    # Silently handle cleanup errors
                    pass
            
            # Add completion message
            Style.print_success("OSINT operation completed successfully!")
            print()
            Style.print_info("Press any key to continue...")
            Style.wait_for_key()  # Instant key detection
