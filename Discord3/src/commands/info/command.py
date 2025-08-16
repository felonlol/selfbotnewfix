"""
This module contains the InfoCommand class.
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.commands.info.messages import get_info_message

class InfoCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        info_message = get_info_message(is_remote)
        await self.controller.send_message(content=f"```\n{info_message}\n```")
