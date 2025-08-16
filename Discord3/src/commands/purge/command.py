"""
This module contains the PurgeCommand class.
"""
import asyncio
import sys
import time
import signal
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.styling import Style

class PurgeCommand(Command):
    def __init__(self, controller):
        super().__init__(controller)
        self._interrupted = False
        self._is_running = False  # Track if purge is currently running
    
    def _signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        self._interrupted = True
    
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        # Don't start if already interrupted from previous run
        if self._interrupted:
            self._interrupted = False  # Reset the flag
        
        # Don't run if already running
        if self._is_running:
            Style.print_warning("Purge is already running. Please wait for it to complete or use Ctrl+C to stop it.")
            return
        
        # Clear screen and display OSINT banner
        Style.clear_screen()
        Style.display_osint_banner()
        print()  # Add some spacing after banner
        
        # Set up signal handler for Ctrl+C
        original_handler = signal.signal(signal.SIGINT, self._signal_handler)
        
        try:
            self._is_running = True
            controller = self.controller
            controller.current_rate_limit_pause = 0
            
            # Ask for confirmation before starting instead of auto-sending message
            Style.print_warning("This will delete YOUR messages from this chat.")
            if args and args[0].isdigit():
                confirm = Style.print_input_prompt(f"Delete up to {args[0]} of your messages? (y/n) -> ")
            else:
                confirm = Style.print_input_prompt("Delete ALL of your messages? (y/n) -> ")
                
            if confirm.lower() != 'y':
                Style.print_info("Purge cancelled.")
                return
            
            # Now send the initiation message since user confirmed
            await controller.send_message("Initiating purge protocol...")
            
            # Force use of standard purge method (old method)
            result = await self._execute_standard_purge(args, is_remote, message_context)
            
            return result
            
        finally:
            # Reset state
            self._is_running = False
            self._interrupted = False
            # Restore original signal handler
            signal.signal(signal.SIGINT, original_handler)
    
    async def _execute_bulk_purge(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        """Execute purge using bulk delete API."""
        controller = self.controller
        
        try:
            # Get purge parameters
            limit = None
            if args and args[0].isdigit():
                limit = int(args[0])
            
            # Collect messages to delete
            Style.print_info("📊 Collecting messages for bulk deletion...")
            message_ids = await controller.bulk_delete_api.smart_message_collection(
                channel_id=controller.channel_id,
                token=controller.token,
                limit=limit,
                author_id=controller.user_id  # Only delete own messages
            )
            
            if not message_ids:
                Style.print_warning("No messages found to delete")
                return
            
            # Estimate deletion time
            time_estimate = await controller.bulk_delete_api.estimate_deletion_time(len(message_ids))
            Style.print_info(f"⏱️ Estimated deletion time: {time_estimate['estimated_minutes']:.1f} minutes")
            Style.print_info(f"📦 Bulk operations: {time_estimate['bulk_operations']}")
            Style.print_info(f"🔄 Individual operations: {time_estimate['individual_operations']}")
            
            # Confirm before proceeding
            if len(message_ids) > 50:
                confirm = Style.print_input_prompt(f"Delete {len(message_ids)} messages? (y/n) -> ")
                if confirm.lower() != 'y':
                    Style.print_info("Purge cancelled")
                    return
            
            # Execute bulk deletion
            def progress_callback(status):
                Style.print_info(f"🔄 {status}")
            
            results = await controller.bulk_delete_api.bulk_delete_messages(
                channel_id=controller.channel_id,
                message_ids=message_ids,
                token=controller.token,
                progress_callback=progress_callback
            )
            
            # Display results
            total_deleted = results["bulk_deleted"] + results["individually_deleted"]
            Style.print_success(f"✅ Purge completed!")
            Style.print_info(f"📊 Results:")
            Style.print_info(f"   • Bulk deleted: {results['bulk_deleted']}")
            Style.print_info(f"   • Individually deleted: {results['individually_deleted']}")
            Style.print_info(f"   • Total deleted: {total_deleted}")
            Style.print_info(f"   • Failed: {results['failed']}")
            
            if results["errors"]:
                Style.print_warning(f"⚠️ {len(results['errors'])} errors occurred")
                for error in results["errors"][:3]:  # Show first 3 errors
                    Style.print_error(f"   • {error}")
            
        except Exception as e:
            Style.print_error(f"Bulk purge failed: {e}")
            Style.print_info("Falling back to standard purge method...")
            await self._execute_standard_purge(args, is_remote, message_context)
    
    async def _execute_standard_purge(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        """Execute standard purge method."""
        controller = self.controller
        last_message_id = None
        deleted_count = 0
        running = True
        rate_limit_delay = 5.0  # Start with 5 seconds when rate limited

        while running and not self._interrupted:
            try:
                # Check for interruption before fetching messages
                if self._interrupted:
                    # Silent interruption - exit cleanly
                    return  # Exit without sending completion message
                    
                url = f"{controller.MESSAGES_URL}?limit=100"
                if last_message_id:
                    url += f"&before={last_message_id}"

                async with controller.session.get(url) as res:
                    if res.status != 200:
                        print()  # New line for error
                        Style.print_error(f"Failed to fetch messages (Status: {res.status}). Pausing...")
                        await asyncio.sleep(5)
                        continue

                    messages = await res.json()

                if not messages:
                    running = False
                    continue

                own_messages = [msg for msg in messages if msg["author"]["id"] == controller.user_id]
                
                if not own_messages:
                    last_message_id = messages[-1]["id"]
                    continue

                for message in own_messages:
                    # Check for interruption before each deletion
                    if self._interrupted:
                        # Silent interruption - no warning message
                        running = False
                        break
                    
                    result = await self._delete_single_message(controller, message["id"])
                    if result["success"]:
                        deleted_count += 1
                        # Update the same line with simple counter
                        print(f"\r[STATUS] [{time.strftime('%H:%M')}] Deleted {deleted_count} messages...", end="", flush=True)
                        # Don't reset rate limit delay - let it keep accumulating
                        # No delay for successful deletions - maximum speed!
                    else:
                        if result["rate_limited"]:
                            # Progressive rate limiting: 5s, 10s, 15s, 20s, etc.
                            print(f"\r\033[K", end="", flush=True)  # Clear line
                            Style.print_warning(f"Rate limited. Waiting {rate_limit_delay:.0f}s...")
                            
                            # Sleep with interruption checking
                            sleep_time = rate_limit_delay
                            while sleep_time > 0 and not self._interrupted:
                                await asyncio.sleep(min(1.0, sleep_time))
                                sleep_time -= 1.0
                            
                            if self._interrupted:
                                # Silent interruption during rate limit wait
                                return  # Exit without sending completion message
                                
                            rate_limit_delay += 5.0  # Add 5 seconds each time
                            if rate_limit_delay > 30.0:  # Cap at 30 seconds
                                rate_limit_delay = 30.0
                            
                            # Print progress again after rate limit using inline format
                            print(f"\r[STATUS] [{time.strftime('%H:%M')}] Deleted {deleted_count} messages...", end="", flush=True)

                last_message_id = messages[-1]["id"]

            except Exception as e:
                print()  # Ensure we're on a new line for error messages
                await controller.send_message(f"An unexpected error occurred during purge: {e}")
                break

        print()  # Ensure we're on a new line after completion
        if not self._interrupted:
            await controller.send_message(f"Purge completed! Deleted {deleted_count} messages.")
        else:
            # Don't send completion message if interrupted
            Style.print_info(f"Purge stopped. Deleted {deleted_count} messages before interruption.")

    async def _delete_single_message(self, controller, message_id: str) -> dict:
        """Delete a single message and return detailed status."""
        try:
            async with controller.session.delete(f"{controller.BASE_URL}/channels/{controller.channel_id}/messages/{message_id}") as res:
                if res.status == 204:
                    return {"success": True, "rate_limited": False}
                elif res.status == 429:
                    # Rate limited - return rate limit info
                    return {"success": False, "rate_limited": True}
                else:
                    return {"success": False, "rate_limited": False}
        except Exception:
            return {"success": False, "rate_limited": False}
