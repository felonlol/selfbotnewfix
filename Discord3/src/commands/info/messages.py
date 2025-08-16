"""
Info command message formatting.
"""

def get_info_message(is_remote: bool) -> str:
    """Generate the info message based on whether it's remote or local."""
    info_message = """
--- Bot Commands ---
`/info`          : Show this help menu.
`/userinfo [ID]` : Get profile info. Scans target if no ID is given.
`/pfp <ID>`      : Get the profile picture/avatar of a user ID.
`/changedm <ID>` : Change the DM target to a new user.
`/roblox <year>` : Find a random Roblox account from a specific year and get its info.
`/robloxinfo <user>`: Get info on a Roblox account.
`/serverinfo <ID>`: Get detailed server information and statistics.
`/purge`         : Delete all of your messages in this DM.
`/repeat <amt> <msg>`: Send a message multiple times.
`/mention <amt> <msg>`: Mention the user multiple times.
`/autoleavegc`   : Leave all group chats in your DMs.
`/autoreply`     : AI auto-reply for DMs (start/stop/status).
`/autoreadd <gc_id> <user_id>`: Auto re-add user to group chat when they leave.
"""
    if not is_remote:
        info_message += """`/autoreact`      : Toggle auto-react mode for incoming messages.
`exit`           : Quit the manual controller."""
    else:
        info_message += "`/react`         : React to the last message with 💀 and 💔."
    
    return info_message
