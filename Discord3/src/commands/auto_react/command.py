"""
This module contains the AutoReactCommand class.
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.managers.auto_react_manager import AutoReactManager

class AutoReactCommand(Command):
    
    def __init__(self, controller):
        super().__init__(controller)
        self.auto_react_manager = AutoReactManager(controller)
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        if is_remote: return
        await self.auto_react_manager.toggle()
