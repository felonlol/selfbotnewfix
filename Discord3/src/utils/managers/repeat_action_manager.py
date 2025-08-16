"""
Repeat action manager for Discord message repetition.
"""
import asyncio
from typing import List
from src.utils.styling import Style

class RepeatActionManager:
    """Manages repeat actions for Discord messages."""
    
    def __init__(self, controller):
        self.controller = controller
    
    async def execute_repeat_action(self, args: List[str], message_format: str, action_type: str):
        """Generic handler for repeat and mention commands."""
        if len(args) < 2 or not args[0].isdigit():
            await self.controller.send_message(f"Usage: `/{action_type} <amount> <message>`")
            return

        amount = int(args[0])
        message = " ".join(args[1:])
        # No delay - maximum speed

        for i in range(amount):
            formatted_message = message_format.format(recipient_id=self.controller.recipient_id, message=message)
            await self.controller.send_message(content=formatted_message)
            Style.print_info(f"Sent message {i+1}/{amount}")
            # No delay between messages - instant sending
        Style.print_success(f"Finished sending {amount} messages.")
