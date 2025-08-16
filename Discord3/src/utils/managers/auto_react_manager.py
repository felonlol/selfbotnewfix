"""
Auto-react manager for Discord messages.
"""
import asyncio
from typing import Optional
from src.utils.styling import Style

class AutoReactManager:
    """Manages auto-react functionality for Discord messages."""
    
    def __init__(self, controller):
        self.controller = controller
        self.auto_react_active = False
        self.auto_react_task: Optional[asyncio.Task] = None
    
    async def toggle(self):
        """Toggles the auto-react feature on or off."""
        self.auto_react_active = not self.auto_react_active
        if self.auto_react_active:
            Style.print_success("Auto-react enabled - running completely silent for maximum speed.")
            Style.print_info("Auto-react will operate invisibly in the background with zero delay.")
            # Start the background task
            self.auto_react_task = asyncio.create_task(self._check_for_reactions())
        else:
            Style.print_success("Auto-react disabled.")
            # Stop the background task
            if self.auto_react_task:
                self.auto_react_task.cancel()
                self.auto_react_task = None
    
    def get_status(self):
        """Get auto-react status."""
        return {
            "active": self.auto_react_active,
            "task_running": self.auto_react_task is not None and not self.auto_react_task.done()
        }
    
    async def _check_for_reactions(self):
        """Periodically checks for new messages from the target and reacts silently."""
        last_checked_id = None
        check_interval = self.controller.config.get("autoreact_check_interval_s", 2.0)
        
        # Fetch the last message to start (silently)
        try:
            async with self.controller.session.get(f"{self.controller.MESSAGES_URL}?limit=1") as res:
                if res.status == 200:
                    messages = await res.json()
                    if messages:
                        last_checked_id = messages[0]['id']
                        # Silent initialization - no print
        except Exception:
            # Silent error handling - no print
            pass

        while self.auto_react_active:
            try:
                url = f"{self.controller.MESSAGES_URL}?limit=5"
                if last_checked_id:
                    url += f"&after={last_checked_id}"

                async with self.controller.session.get(url) as res:
                    if res.status == 200:
                        messages = await res.json()
                        # Filter for messages from the recipient that we haven't processed
                        new_messages = [
                            msg for msg in reversed(messages) # Process oldest to newest
                            if msg['author']['id'] == self.controller.recipient_id
                        ]
                        
                        if new_messages:
                            # Complete silence - no console output for maximum speed
                            for msg in new_messages:
                                await self.controller.react_to_message(msg['id'], '💀')
                                await self.controller.react_to_message(msg['id'], '💔')
                                last_checked_id = msg['id'] # Update to the newest message ID
                        # Completely silent operation - no messages at all
                    
                # No delay for maximum speed - continuous monitoring

            except asyncio.CancelledError:
                # Silent cancellation - no message needed
                break
            except Exception as e:
                # Only print errors, not routine scanning messages
                Style.print_error(f"Auto-react error: {e}")
                await asyncio.sleep(10) # Wait longer after an error
