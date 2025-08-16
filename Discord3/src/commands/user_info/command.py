"""
This module contains the UserInfoCommand class.
"""
import os
import re
import asyncio
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.api.discord_api import get_user_info
from src.utils.styling import Style
from src.commands.user_info.formatter import format_user_info_to_text

class UserInfoCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Clear screen and display OSINT banner
        Style.clear_screen()
        Style.display_osint_banner()
        print()  # Add some spacing after banner
        
        # Enhanced UX: Always ask for user ID for fresh scanning
        if args:
            user_id = args[0]
        else:
            # Always ask for user ID - don't use saved target
            # Get user ID with styled prompt
            prompt_text = "Enter target User ID -> "
            user_id = Style.print_input_prompt(prompt_text)
            
            if not user_id.strip():
                Style.print_error("❌ No User ID provided. Returning to main menu...")
                await asyncio.sleep(1)
                return
            
            # Clean the input
                user_id = user_id.strip()
        
        # Show scanning message for better UX
        Style.print_scanning(f"Gathering intelligence on user ID: {user_id}")
        await self.controller.send_message(f"Fetching info for user ID: `{user_id}`...")
        
        info_data = await get_user_info(user_id, self.controller.session)
        
        if isinstance(info_data, dict):
            Style.print_info("User information successfully gathered!")
            
            info_text = format_user_info_to_text(info_data)
            username = info_data.get('user', {}).get('username', 'user')
            sanitized_username = re.sub(r'[\\/*?:"<>|]', '', username)
            file_name = f"user_info_{sanitized_username}.txt"
            temp_file_path = os.path.join(os.getcwd(), file_name)
            
            try:
                # Write the info to a temporary file
                with open(temp_file_path, "w", encoding="utf-8") as f:
                    f.write(info_text)
                
                # Send the file using the dedicated send_file method
                await self.controller.send_file(temp_file_path)
                # Removed the "User info file sent" message
                
            except Exception as e:
                await self.controller.send_message(content=f"Error processing user info: {str(e)}")
                Style.print_error(f"Error in user_info_command: {str(e)}")
            finally:
                # Clean up the temporary file silently
                try:
                    # Small delay to ensure file operations are complete
                    await asyncio.sleep(0.5)
                    if os.path.exists(temp_file_path):
                        os.remove(temp_file_path)
                        # Removed the "Temporary files cleaned up" message
                except Exception:
                    # Silently handle cleanup errors
                    pass
                
                # Add completion message
                Style.print_success("OSINT operation completed successfully!")
                print()
                Style.print_info("Press any key to continue...")
                Style.wait_for_key()  # Instant key detection
                
        else:
            Style.print_error("❌ Failed to gather user information")
            await self.controller.send_message(content=info_data)
            print()
            Style.print_info("Press any key to continue...")
            Style.wait_for_key()  # Instant key detection
