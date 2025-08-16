"""
This module contains the AutoReaddCommand class.
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.managers.auto_readd_manager import AutoReaddManager

class AutoReaddCommand(Command):
    
    def __init__(self, controller):
        super().__init__(controller)
        self.auto_readd_manager = AutoReaddManager(controller)
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        if is_remote: 
            return
            
        if len(args) == 0:
            await self.controller.send_message("Usage: `/autoreadd <group_chat_id> <user_id>` or `/autoreadd list`")
            return
        
        # Handle list command
        if args[0].lower() == "list":
            await self.auto_readd_manager.list_available_groups()
            return
            
        if len(args) < 2:
            await self.controller.send_message("Usage: `/autoreadd <group_chat_id> <user_id>` or `/autoreadd list`")
            return
            
        try:
            group_chat_id = args[0]
            user_id = args[1]
            
            # Validate IDs are numeric
            if not group_chat_id.isdigit() or not user_id.isdigit():
                await self.controller.send_message("❌ Group chat ID and user ID must be numeric")
                return
                
            await self.auto_readd_manager.toggle_auto_readd(group_chat_id, user_id)
            
        except Exception as e:
            await self.controller.send_message(f"❌ Error setting up auto re-add: {str(e)}")
