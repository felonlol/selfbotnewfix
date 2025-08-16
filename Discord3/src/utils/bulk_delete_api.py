"""
Bulk delete API for faster message deletion using Discord's bulk endpoints.
"""
import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from src.utils.styling import Style

class BulkDeleteAPI:
    """Enhanced bulk delete functionality for Discord messages."""
    
    def __init__(self, session: aiohttp.ClientSession, smart_rate_limiter):
        self.session = session
        self.smart_rate_limiter = smart_rate_limiter
        self.max_bulk_size = 100  # Discord's limit
        self.bulk_age_limit = 14  # Days - Discord's bulk delete age limit
        
    async def bulk_delete_messages(self, channel_id: str, message_ids: List[str], 
                                 token: str, progress_callback=None) -> Dict[str, Any]:
        """
        Bulk delete messages using Discord's bulk delete endpoint.
        
        Args:
            channel_id: Channel ID where messages are located
            message_ids: List of message IDs to delete
            token: Discord token
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary with deletion results and statistics
        """
        if not message_ids:
            return {"success": True, "deleted": 0, "failed": 0, "errors": []}
        
        # Filter messages by age (bulk delete only works on messages < 14 days old)
        bulk_eligible, individual_delete = await self._filter_messages_by_age(
            channel_id, message_ids, token
        )
        
        results = {
            "success": True,
            "bulk_deleted": 0,
            "individually_deleted": 0,
            "failed": 0,
            "errors": [],
            "total_processed": len(message_ids)
        }
        
        Style.print_info(f"Processing {len(message_ids)} messages...")
        Style.print_info(f"Bulk eligible: {len(bulk_eligible)}, Individual: {len(individual_delete)}")
        
        # Process bulk deletions
        if bulk_eligible:
            bulk_results = await self._process_bulk_deletions(
                channel_id, bulk_eligible, token, progress_callback
            )
            results["bulk_deleted"] = bulk_results["deleted"]
            results["failed"] += bulk_results["failed"]
            results["errors"].extend(bulk_results["errors"])
        
        # Process individual deletions for older messages
        if individual_delete:
            individual_results = await self._process_individual_deletions(
                channel_id, individual_delete, token, progress_callback
            )
            results["individually_deleted"] = individual_results["deleted"]
            results["failed"] += individual_results["failed"]
            results["errors"].extend(individual_results["errors"])
        
        # Calculate success rate
        total_deleted = results["bulk_deleted"] + results["individually_deleted"]
        success_rate = (total_deleted / len(message_ids)) * 100 if message_ids else 100
        
        Style.print_success(f"Deletion complete! {total_deleted}/{len(message_ids)} messages deleted ({success_rate:.1f}%)")
        
        return results
    
    async def _filter_messages_by_age(self, channel_id: str, message_ids: List[str], 
                                    token: str) -> tuple[List[str], List[str]]:
        """Filter messages into bulk-eligible and individual delete categories."""
        bulk_eligible = []
        individual_delete = []
        
        # Calculate age cutoff (14 days ago)
        cutoff_time = datetime.utcnow() - timedelta(days=self.bulk_age_limit)
        cutoff_snowflake = int((cutoff_time.timestamp() - 1420070400) * 1000) << 22
        
        for message_id in message_ids:
            try:
                # Extract timestamp from Discord snowflake
                message_snowflake = int(message_id)
                if message_snowflake > cutoff_snowflake:
                    bulk_eligible.append(message_id)
                else:
                    individual_delete.append(message_id)
            except ValueError:
                # Invalid message ID
                individual_delete.append(message_id)
        
        return bulk_eligible, individual_delete
    
    async def _process_bulk_deletions(self, channel_id: str, message_ids: List[str], 
                                    token: str, progress_callback=None) -> Dict[str, Any]:
        """Process messages using Discord's bulk delete endpoint."""
        results = {"deleted": 0, "failed": 0, "errors": []}
        
        # Split into chunks of max_bulk_size
        chunks = [message_ids[i:i + self.max_bulk_size] 
                 for i in range(0, len(message_ids), self.max_bulk_size)]
        
        for i, chunk in enumerate(chunks):
            try:
                # Apply rate limiting
                if self.smart_rate_limiter:
                    await self.smart_rate_limiter.wait_for_rate_limit("bulk_delete")
                
                # Prepare bulk delete request
                url = f"https://discord.com/api/v9/channels/{channel_id}/messages/bulk-delete"
                headers = {
                    "Authorization": token,
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "messages": chunk
                }
                
                # Send bulk delete request
                async with self.session.post(url, headers=headers, json=payload) as response:
                    if response.status == 204:
                        # Success
                        results["deleted"] += len(chunk)
                        Style.print_success(f"Bulk deleted chunk {i+1}/{len(chunks)} ({len(chunk)} messages)")
                    elif response.status == 429:
                        # Rate limited
                        Style.print_warning("Rate limited during bulk delete")
                        retry_after = await self._handle_rate_limit(response)
                        await asyncio.sleep(retry_after)
                        # Retry the chunk
                        continue
                    else:
                        # Error
                        error_text = await response.text()
                        error_msg = f"Bulk delete failed for chunk {i+1}: {response.status} - {error_text}"
                        Style.print_error(error_msg)
                        results["failed"] += len(chunk)
                        results["errors"].append(error_msg)
                
                # Update progress
                if progress_callback:
                    progress = ((i + 1) / len(chunks)) * 100
                    progress_callback(f"Bulk deleting... {progress:.1f}%")
                
            except Exception as e:
                error_msg = f"Exception during bulk delete chunk {i+1}: {e}"
                Style.print_error(error_msg)
                results["failed"] += len(chunk)
                results["errors"].append(error_msg)
        
        return results
    
    async def _process_individual_deletions(self, channel_id: str, message_ids: List[str], 
                                          token: str, progress_callback=None) -> Dict[str, Any]:
        """Process older messages using individual delete requests."""
        results = {"deleted": 0, "failed": 0, "errors": []}
        
        Style.print_info(f"Processing {len(message_ids)} older messages individually...")
        
        for i, message_id in enumerate(message_ids):
            try:
                # Apply rate limiting
                if self.smart_rate_limiter:
                    await self.smart_rate_limiter.wait_for_rate_limit("individual_delete")
                
                # Prepare individual delete request
                url = f"https://discord.com/api/v9/channels/{channel_id}/messages/{message_id}"
                headers = {
                    "Authorization": token,
                    "Content-Type": "application/json"
                }
                
                # Send delete request
                async with self.session.delete(url, headers=headers) as response:
                    if response.status == 204:
                        # Success
                        results["deleted"] += 1
                        if (i + 1) % 10 == 0:  # Progress every 10 deletions
                            Style.print_success(f"Individually deleted {i+1}/{len(message_ids)} messages")
                    elif response.status == 429:
                        # Rate limited
                        retry_after = await self._handle_rate_limit(response)
                        await asyncio.sleep(retry_after)
                        # Retry the message
                        continue
                    elif response.status == 404:
                        # Message not found (already deleted or doesn't exist)
                        results["deleted"] += 1  # Count as success
                    else:
                        # Error
                        error_text = await response.text()
                        error_msg = f"Individual delete failed for message {message_id}: {response.status}"
                        results["failed"] += 1
                        results["errors"].append(error_msg)
                
                # Update progress
                if progress_callback:
                    progress = ((i + 1) / len(message_ids)) * 100
                    progress_callback(f"Individual deleting... {progress:.1f}%")
                
            except Exception as e:
                error_msg = f"Exception during individual delete {message_id}: {e}"
                results["failed"] += 1
                results["errors"].append(error_msg)
        
        return results
    
    async def _handle_rate_limit(self, response: aiohttp.ClientResponse) -> float:
        """Handle rate limit response and return retry delay."""
        try:
            rate_limit_data = await response.json()
            retry_after = rate_limit_data.get('retry_after', 5.0)
            Style.print_warning(f"Rate limited. Waiting {retry_after:.1f} seconds...")
            return retry_after
        except:
            # Fallback delay
            return 5.0
    
    async def smart_message_collection(self, channel_id: str, token: str, 
                                     limit: int = None, before: str = None,
                                     author_id: str = None, contains: str = None) -> List[str]:
        """
        Smart message collection with filtering options.
        
        Args:
            channel_id: Channel to collect from
            token: Discord token
            limit: Maximum messages to collect
            before: Collect messages before this message ID
            author_id: Only collect messages from this author
            contains: Only collect messages containing this text
            
        Returns:
            List of message IDs matching criteria
        """
        message_ids = []
        collected = 0
        last_message_id = before
        
        Style.print_info(f"Collecting messages from channel {channel_id}...")
        
        while True:
            try:
                # Apply rate limiting
                if self.smart_rate_limiter:
                    await self.smart_rate_limiter.wait_for_rate_limit("message_fetch")
                
                # Build URL with parameters
                url = f"https://discord.com/api/v9/channels/{channel_id}/messages"
                params = {"limit": min(100, (limit - collected) if limit else 100)}
                
                if last_message_id:
                    params["before"] = last_message_id
                
                headers = {
                    "Authorization": token,
                    "Content-Type": "application/json"
                }
                
                # Fetch messages
                async with self.session.get(url, headers=headers, params=params) as response:
                    if response.status != 200:
                        Style.print_error(f"Failed to fetch messages: {response.status}")
                        break
                    
                    messages = await response.json()
                    
                    if not messages:
                        # No more messages
                        break
                    
                    # Filter messages based on criteria
                    for message in messages:
                        # Check author filter
                        if author_id and message.get('author', {}).get('id') != author_id:
                            continue
                        
                        # Check content filter
                        if contains and contains.lower() not in message.get('content', '').lower():
                            continue
                        
                        message_ids.append(message['id'])
                        collected += 1
                        
                        # Check limit
                        if limit and collected >= limit:
                            break
                    
                    # Update last message ID for pagination
                    last_message_id = messages[-1]['id']
                    
                    # Check if we've hit the limit
                    if limit and collected >= limit:
                        break
                    
                    # Check if we got fewer messages than requested (end of channel)
                    if len(messages) < params["limit"]:
                        break
                    
                    # Progress update
                    if collected % 100 == 0:
                        Style.print_info(f"Collected {collected} messages...")
            
            except Exception as e:
                Style.print_error(f"Error collecting messages: {e}")
                break
        
        Style.print_success(f"Collected {len(message_ids)} messages matching criteria")
        return message_ids
    
    async def estimate_deletion_time(self, message_count: int) -> Dict[str, Any]:
        """Estimate how long deletion will take."""
        # Estimate based on current rate limits
        bulk_messages = min(message_count, message_count * 0.8)  # Assume 80% can be bulk deleted
        individual_messages = message_count - bulk_messages
        
        # Bulk delete timing (with rate limits)
        bulk_chunks = (bulk_messages / self.max_bulk_size) if bulk_messages else 0
        bulk_time = bulk_chunks * 2  # ~2 seconds per bulk request with rate limiting
        
        # Individual delete timing
        individual_time = individual_messages * 1.5  # ~1.5 seconds per individual delete
        
        total_time = bulk_time + individual_time
        
        return {
            "estimated_seconds": total_time,
            "estimated_minutes": total_time / 60,
            "bulk_operations": int(bulk_chunks),
            "individual_operations": int(individual_messages),
            "bulk_time": bulk_time,
            "individual_time": individual_time
        }
