"""
This module contains the ServerInfoCommand class.
"""
import aiohttp
import asyncio
import os
import re
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.styling import Style
from src.commands.server_info.formatter import format_server_info_to_text

class ServerInfoCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Clear screen and display OSINT banner
        Style.clear_screen()
        Style.display_osint_banner()
        print()  # Add some spacing after banner
        
        # Enhanced UX: Always ask for server ID for fresh scanning
        if args:
            server_id = args[0]
        else:
            # Always ask for server ID - don't use saved target
            # Get server ID with styled prompt
            prompt_text = "Enter target Server ID -> "
            server_id = Style.print_input_prompt(prompt_text)
            
            if not server_id.strip():
                Style.print_error("❌ No Server ID provided. Returning to main menu...")
                await asyncio.sleep(1)
                return
            
            # Clean the input
            server_id = server_id.strip()
        
        # Validate server ID format (should be numeric and reasonable length)
        if not server_id.isdigit() or len(server_id) < 15 or len(server_id) > 20:
            Style.print_error("❌ Invalid server ID format. Please provide a valid Discord server ID.")
            await asyncio.sleep(2)
            return
        
        # Show scanning message for better UX
        Style.print_scanning(f"Gathering intelligence on server ID: {server_id}")
        await self.controller.send_message(f"Fetching detailed server information for ID: `{server_id}`...")

        try:
            # Fetch basic server info
            server_url = f"https://discord.com/api/v10/guilds/{server_id}?with_counts=true"
            
            async with self.controller.session.get(server_url) as res:
                if res.status == 404:
                    await self.controller.send_message(content="Server not found or bot doesn't have access to it.")
                    return
                elif res.status == 403:
                    await self.controller.send_message(content="Access denied. Bot doesn't have permission to view this server.")
                    return
                elif res.status != 200:
                    await self.controller.send_message(content=f"Failed to fetch server info (Status: {res.status})")
                    return
                
                server_data = await res.json()
            
            Style.print_info("Server information successfully gathered!")
            
            # Fetch channels
            channels_url = f"https://discord.com/api/v10/guilds/{server_id}/channels"
            try:
                async with self.controller.session.get(channels_url) as res:
                    channels_data = await res.json() if res.status == 200 else []
            except:
                channels_data = []
            
            # Fetch roles
            roles_url = f"https://discord.com/api/v10/guilds/{server_id}/roles"
            try:
                async with self.controller.session.get(roles_url) as res:
                    roles_data = await res.json() if res.status == 200 else []
            except:
                roles_data = []
            
            # Fetch emojis
            emojis_url = f"https://discord.com/api/v10/guilds/{server_id}/emojis"
            try:
                async with self.controller.session.get(emojis_url) as res:
                    emojis_data = await res.json() if res.status == 200 else []
            except:
                emojis_data = []
            
            # Fetch stickers
            stickers_url = f"https://discord.com/api/v10/guilds/{server_id}/stickers"
            try:
                async with self.controller.session.get(stickers_url) as res:
                    stickers_data = await res.json() if res.status == 200 else []
            except:
                stickers_data = []
            
            # Fetch ban count
            bans_url = f"https://discord.com/api/v10/guilds/{server_id}/bans"
            bans_count = 0
            try:
                async with self.controller.session.get(bans_url) as res:
                    if res.status == 200:
                        bans_data = await res.json()
                        bans_count = len(bans_data) if isinstance(bans_data, list) else 0
            except:
                bans_count = 0
            
            # Fetch invites
            invites_url = f"https://discord.com/api/v10/guilds/{server_id}/invites"
            try:
                async with self.controller.session.get(invites_url) as res:
                    invites_data = await res.json() if res.status == 200 else []
            except:
                invites_data = []
            
            # Fetch members for accurate counts and bot detection
            members_url = f"https://discord.com/api/v10/guilds/{server_id}/members?limit=1000"
            try:
                async with self.controller.session.get(members_url) as res:
                    if res.status == 200:
                        members_data = await res.json()
                        Style.print_info(f"Successfully fetched {len(members_data)} members")
                    else:
                        Style.print_error(f"Failed to fetch members (Status: {res.status})")
                        members_data = []
            except Exception as e:
                Style.print_error(f"Error fetching members: {str(e)}")
                members_data = []
            
            # Format the information
            info_text = format_server_info_to_text(
                server_data, channels_data, roles_data, emojis_data, 
                stickers_data, bans_count, invites_data, members_data
            )
            
            # Create and send file
            server_name = server_data.get('name', 'Unknown')
            sanitized_name = re.sub(r'[\\/*?:"<>|]', '', server_name)  # Sanitize filename
            file_name = f"server_info_{sanitized_name}_{server_id}.txt"
            temp_file_path = os.path.join(os.getcwd(), file_name)
            
            try:
                # Write the info to a temporary file
                with open(temp_file_path, "w", encoding="utf-8") as f:
                    f.write(info_text)
                
                # Send the file using the dedicated send_file method
                await self.controller.send_file(temp_file_path)
                # Removed the "Server info file sent" message
                
            except Exception as e:
                await self.controller.send_message(content=f"Error processing server info: {str(e)}")
                Style.print_error(f"Error in server_info_command: {str(e)}")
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
                    
        except Exception as e:
            Style.print_error("❌ Failed to gather server information")
            await self.controller.send_message(content=f"An error occurred while fetching server information: {str(e)}")
            Style.print_error(f"ServerInfo command error: {str(e)}")
            print()
            Style.print_info("Press any key to continue...")
            Style.wait_for_key()  # Instant key detection
