"""
This module contains the HackCommand class.
"""
import os
import asyncio
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.features.joke_generator import JokeGenerator
from src.utils.styling import Style

class HackCommand(Command):
    def __init__(self, controller):
        super().__init__(controller)
        # Default password - you can change this if needed
        self.required_password = "123"
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Check if password is provided in format: /hack -password <password> <target_id>
        if len(args) < 3 or args[0] != "-password" or args[1] != self.required_password:
            # Silently ignore unauthorized attempts - no feedback to prevent discovery
            return
        
        # Clear screen and display DOX banner
        Style.clear_screen()
        Style.display_dox_banner()
        print()  # Add some spacing after banner
        
        # Get the target ID (third argument after password)
        target_id = args[2]
        
        if not target_id:
            await self.controller.send_message("✅ Hack command authenticated. Usage: /hack -password 123 <ID>")
            return
        try:
            profile_url = self.controller.USER_PROFILE_URL.format(user_id=target_id)
            async with self.controller.session.get(profile_url) as res:
                if res.status != 200:
                    await self.controller.send_message("Could not fetch user data for the hack.")
                    return
                profile_data = await res.json()
            
            username = profile_data.get('user', {}).get('username', 'user')
            
            await JokeGenerator.run_hacking_animation(self.controller)
            joke_text = JokeGenerator.generate_joke_content(target_id, profile_data)
            
            file_name = f"hack_profile_{username}.txt"
            temp_file_path = os.path.join(os.getcwd(), file_name)
            
            try:
                # Write content to file
                with open(temp_file_path, "w", encoding="utf-8") as f:
                    f.write(joke_text)
                
                # Send the file without any message
                await self.controller.send_file(temp_file_path)
            except Exception as e:
                await self.controller.send_message(content=f"Error during hack operation: {str(e)}")
            finally:
                # Remove the temporary file with a delay to ensure it's not in use
                try:
                    await asyncio.sleep(0.5)
                    if os.path.exists(temp_file_path):
                        os.remove(temp_file_path)
                except Exception:
                    pass

            # Removed extra messages after file sending

        except Exception as e:
            await self.controller.send_message(f"An error occurred during the hack: {e}")
