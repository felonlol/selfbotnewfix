"""
Base class for all commands.
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from src.controllers.discord_controller import DiscordController

class Command:
    def __init__(self, controller: "DiscordController"):
        self.controller = controller
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        raise NotImplementedError
