"""
Auto Reply command implementation.
"""
import asyncio
import random
from typing import List, Optional, Dict, Any

from src.commands.base import Command
from src.utils.styling import Style
from src.utils.managers.auto_reply_manager import AutoReplyManager

class AutoReplyCommand(Command):
    """Manage AI auto-reply functionality for DMs."""
    
    def __init__(self, controller):
        super().__init__(controller)
        self.auto_reply_manager = AutoReplyManager(controller)
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        """Execute the auto-reply command."""
        try:
            # If no arguments provided, start auto-reply directly
            if not args:
                await self._start_auto_reply_with_ctrl_c()
            elif args[0].lower() == "start":
                await self._start_auto_reply_with_ctrl_c()
            elif args[0].lower() == "stop":
                await self.auto_reply_manager.stop()
            elif args[0].lower() == "status":
                status = self.auto_reply_manager.get_status()
                if status["active"]:
                    Style.print_info(f"Processed messages: {status['processed_count']}")
                    Style.print_info(f"Mode: {status['mode']}")
                else:
                    Style.print_info("Auto-reply is currently INACTIVE")
            else:
                Style.print_info("Auto-reply commands:")
                Style.print_info("  /autoreply        - Start AI auto-reply for DMs (Ctrl+C to stop)")
                Style.print_info("  /autoreply start  - Start AI auto-reply for DMs")
                Style.print_info("  /autoreply stop   - Stop auto-reply")
                Style.print_info("  /autoreply status - Check auto-reply status")
                
        except Exception as e:
            Style.print_error(f"Error in auto-reply command: {e}")
            await self.controller.send_message("❌ Failed to execute auto-reply command.")

    async def _start_auto_reply_with_ctrl_c(self):
        """Start auto-reply with Ctrl+C handling and show encrypted banner art."""
        try:
            # Clear screen and display encrypted banner with gradient effect
            import os, time
            os.system('cls' if os.name == 'nt' else 'clear')
            encrypted_banner = r"""
.                                                      j@@@@@^                                 
                           _@v   p@@@@j           j@@@@@@@@@@@@@@@;          |@@@@M   v@}      
                          @@@@@} >@@@@    v@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@p    @@@@_ _@@@@@     
                          >@@@v    @@     v@@@@@@@@@@@@      p@@@@@@@@@@@a     @@    j@@@_     
                           ^@@     @@@@   |@@@@@@@@@@^ @@@@@@; @@@@@@@@@@p   p@@@     M@;      
                           ^@@            >@@@@@@@@@@ p@@@@@@@ M@@@@@@@@@j            M@;      
                           ^@@@@@@@@@@@}   @@@@@@@@|            >@@@@@@@@;   @@@@@@@@@@@;      
                                           }@@@@@@@|    O@@@    >@@@@@@@M                      
                          |@@@@             @@@@@@@|     M@     >@@@@@@@^            @@@@j     
                          @@@@@@@@@@@@@@@>   @@@@@@|    O@@@    >@@@@@@    @@@@@@@@@@@@@@@     
                            ^                 @@@@@v            }@@@@@^                ^       
                                 p@@@@@@@@@^   M@@@@@@@@@@@@@@@@@@@@@    @@@@@@@@@p            
                                 p@_            ^@@@@@@@@@@@@@@@@@@>            >@a            
                                @@@@O              @@@@@@@@@@@@@@              J@@@@           
                               ;@@@@@                 J@@@@@@p                 @@@@@>          
                                  ;              p@              p@>  M@@_       ;             
                                          @@@@p  p@_  ;      j_  a@@@@@@@@j                    
                                         ^@@@@@@@@@   v@_   O@}       M@@_                     
                                            ;         p@|   O@}      }}                        
                                                    >@@@@@  O@@@@@@@@@@@J                      
                                                     p@@@j         ;@@@@^                     
            """
            for line in encrypted_banner.strip().splitlines():
                colored_line = Style.main_color_gradient(line)
                print(colored_line)
                time.sleep(0.02)
            print()
            # Start auto-reply
            await self.auto_reply_manager.start()
            # Keep running until Ctrl+C
            while True:
                try:
                    while self.auto_reply_manager.auto_reply_active:
                        await asyncio.sleep(1)
                    break
                except KeyboardInterrupt:
                    await self.auto_reply_manager.stop()
                    # Do NOT exit; just stop auto-reply and return to main menu
                    if hasattr(self.controller, 'main_menu'):
                        await self.controller.main_menu()
                    break
        except Exception as e:
            Style.print_error(f"Error starting auto-reply: {e}")
