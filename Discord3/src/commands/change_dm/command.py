"""
This module contains the ChangeDMCommand class.
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command

class ChangeDMCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        import os, time
        from Program.Config.Util import sql_banner
        os.system('cls' if os.name == 'nt' else 'clear')
        print(sql_banner)
        time.sleep(0.5)
        if not args:
            user_id = input("Enter target user ID for DM: ").strip()
        else:
            user_id = args[0]
        await self.controller.change_dm_target(user_id)
        print(f"DM target changed to: {user_id}")
