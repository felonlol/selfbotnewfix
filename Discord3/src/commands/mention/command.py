"""
This module contains the MentionCommand class.
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.managers.repeat_action_manager import RepeatActionManager

class MentionCommand(Command):
    
    def __init__(self, controller):
        super().__init__(controller)
        self.repeat_manager = RepeatActionManager(controller)
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        await self.repeat_manager.execute_repeat_action(args, "<@{recipient_id}> {message}", "mention")
