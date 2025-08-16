"""
This module contains the AutoLeaveGCCommand class.
"""
import asyncio
import aiohttp
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.styling import Style

class AutoLeaveGCCommand(Command):
    """Command to automatically leave all group chats with improved feedback."""
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        controller = self.controller
        Style.print_info("Fetching all DM channels to scan for group chats.")
        status_msg = await controller.send_message("`[1/3]` Scanning for group chats...")

        try:
            async with controller.session.get(controller.USERS_ME_CHANNELS_URL) as res:
                if res.status != 200:
                    msg = f"Failed to fetch DM channels (Status: {res.status})."
                    Style.print_error(msg)
                    await controller.edit_message(status_msg['id'], content=msg)
                    return
                
                channels = await res.json()
        except aiohttp.ClientError as e:
            msg = f"Network error while fetching channels: {e}"
            Style.print_error(msg)
            await controller.edit_message(status_msg['id'], content=msg)
            return

        group_chats = [ch for ch in channels if ch.get('type') == 3]

        if not group_chats:
            msg = "No group chats found."
            Style.print_info(msg)
            await controller.edit_message(status_msg['id'], content=msg)
            return

        total_gcs = len(group_chats)
        msg = f"Found {total_gcs} group chats. Proceeding to leave them."
        Style.print_info(msg)
        await controller.edit_message(status_msg['id'], content=f"`[2/3]` Found {total_gcs} group chats. Starting to leave...")

        left_count = 0
        failed_count = 0
        succeeded_gcs = []
        failed_gcs = []

        for i, gc in enumerate(group_chats):
            gc_id = gc['id']
            recipients = gc.get('recipients', [])
            if gc.get('name'):
                gc_name = gc['name']
            elif recipients:
                gc_name = f"Group with {', '.join([user['username'] for user in recipients[:3]])}"
                if len(recipients) > 3:
                    gc_name += "..."
            else:
                gc_name = f"Unnamed Group (ID: {gc_id})"
            
            Style.print_info(f"Attempting to leave group chat: '{gc_name}' (ID: {gc_id})")
            
            try:
                channel_url = controller.CHANNEL_URL.format(channel_id=gc_id)
                async with controller.session.delete(channel_url) as res:
                    if res.status == 200:
                        Style.print_success(f"Successfully left '{gc_name}'.")
                        left_count += 1
                        succeeded_gcs.append(gc_name)
                    else:
                        response_text = await res.text()
                        Style.print_error(f"Failed to leave '{gc_name}' (Status: {res.status}, Response: {response_text}).")
                        failed_count += 1
                        failed_gcs.append(f"{gc_name} (Status: {res.status})")
                
                progress_text = f"`[2/3]` Leaving groups... ({i + 1}/{total_gcs})"
                await controller.edit_message(status_msg['id'], content=progress_text)
                await asyncio.sleep(1.5)

            except aiohttp.ClientError as e:
                Style.print_error(f"Network error while leaving '{gc_name}': {e}")
                failed_count += 1
                failed_gcs.append(f"{gc_name} (Network Error)")

        final_report_lines = [f"**`[3/3]` Operation Complete**\n"]
        if succeeded_gcs:
            final_report_lines.append(f"**Successfully left {left_count} group chats:**")
            final_report_lines.extend([f"- `{name}`" for name in succeeded_gcs])
        
        if failed_gcs:
            final_report_lines.append(f"\n**Failed to leave {failed_count} group chats:**")
            final_report_lines.extend([f"- `{name}`" for name in failed_gcs])

        final_msg = "\n".join(final_report_lines)
        if len(final_msg) > 2000:
            final_msg = final_msg[:1990] + "... (truncated)"

        Style.print_success(f"Operation complete. Left: {left_count}, Failed: {failed_count}.")
        await controller.edit_message(status_msg['id'], content=final_msg)
