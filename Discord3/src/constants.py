"""
Application constants and enumerations.
"""
from enum import Enum, IntEnum
from typing import Final

class APIEndpoints:
    """Discord API endpoints."""
    BASE_URL: Final[str] = "https://discord.com/api/v10"
    USERS_ME: Final[str] = f"{BASE_URL}/users/@me"
    USERS_ME_CHANNELS: Final[str] = f"{USERS_ME}/channels"
    USER_PROFILE: Final[str] = f"{BASE_URL}/users/{{user_id}}/profile"
    CHANNEL: Final[str] = f"{BASE_URL}/channels/{{channel_id}}"
    MESSAGES: Final[str] = f"{BASE_URL}/channels/{{channel_id}}/messages"
    MESSAGE: Final[str] = f"{BASE_URL}/channels/{{channel_id}}/messages/{{message_id}}"
    TYPING: Final[str] = f"{BASE_URL}/channels/{{channel_id}}/typing"
    REACTIONS: Final[str] = f"{BASE_URL}/channels/{{channel_id}}/messages/{{message_id}}/reactions/{{emoji}}/@me"

class RobloxEndpoints:
    """Roblox API endpoints."""
    BASE_URL: Final[str] = "https://api.roblox.com"
    USERS_URL: Final[str] = f"{BASE_URL}/users"
    USER_BY_USERNAME: Final[str] = f"{BASE_URL}/users/get-by-username"
    USER_PROFILE: Final[str] = f"{BASE_URL}/users/{{user_id}}"
    USER_PRESENCE: Final[str] = "https://presence.roblox.com/v1/presence/users"
    USER_FRIENDS: Final[str] = f"{BASE_URL}/users/{{user_id}}/friends"
    USER_GROUPS: Final[str] = "https://groups.roblox.com/v2/users/{{user_id}}/groups/roles"
    USER_GAMES: Final[str] = "https://games.roblox.com/v2/users/{{user_id}}/games"

class LogLevel(Enum):
    """Logging levels."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class CommandCategory(Enum):
    """Command categories for organization."""
    INFO = "info"
    MODERATION = "moderation"
    AUTOMATION = "automation"
    UTILITY = "utility"
    ROBLOX = "roblox"
    ADMIN = "admin"

class MessageType(IntEnum):
    """Discord message types."""
    DEFAULT = 0
    RECIPIENT_ADD = 1
    RECIPIENT_REMOVE = 2
    CALL = 3
    CHANNEL_NAME_CHANGE = 4
    CHANNEL_ICON_CHANGE = 5
    PINS_ADD = 6
    USER_JOIN = 7
    USER_PREMIUM_GUILD_SUBSCRIPTION = 8
    USER_PREMIUM_GUILD_SUBSCRIPTION_TIER_1 = 9
    USER_PREMIUM_GUILD_SUBSCRIPTION_TIER_2 = 10
    USER_PREMIUM_GUILD_SUBSCRIPTION_TIER_3 = 11

class UserStatus(Enum):
    """User online status."""
    ONLINE = "online"
    IDLE = "idle"
    DND = "dnd"
    INVISIBLE = "invisible"
    OFFLINE = "offline"

class FileExtensions:
    """Supported file extensions."""
    IMAGES: Final[tuple] = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp')
    VIDEOS: Final[tuple] = ('.mp4', '.mov', '.avi', '.webm', '.mkv')
    AUDIO: Final[tuple] = ('.mp3', '.wav', '.flac', '.ogg', '.m4a')
    DOCUMENTS: Final[tuple] = ('.txt', '.pdf', '.doc', '.docx', '.rtf')
    ARCHIVES: Final[tuple] = ('.zip', '.rar', '.7z', '.tar', '.gz')

class Colors:
    """Terminal colors and formatting."""
    # ANSI escape codes
    RESET: Final[str] = '\033[0m'
    BOLD: Final[str] = '\033[1m'
    DIM: Final[str] = '\033[2m'
    UNDERLINE: Final[str] = '\033[4m'
    
    # Foreground colors
    BLACK: Final[str] = '\033[30m'
    RED: Final[str] = '\033[31m'
    GREEN: Final[str] = '\033[32m'
    YELLOW: Final[str] = '\033[33m'
    BLUE: Final[str] = '\033[34m'
    MAGENTA: Final[str] = '\033[35m'
    CYAN: Final[str] = '\033[36m'
    WHITE: Final[str] = '\033[37m'
    
    # Background colors
    BG_BLACK: Final[str] = '\033[40m'
    BG_RED: Final[str] = '\033[41m'
    BG_GREEN: Final[str] = '\033[42m'
    BG_YELLOW: Final[str] = '\033[43m'
    BG_BLUE: Final[str] = '\033[44m'
    BG_MAGENTA: Final[str] = '\033[45m'
    BG_CYAN: Final[str] = '\033[46m'
    BG_WHITE: Final[str] = '\033[47m'

class RateLimits:
    """Rate limiting constants."""
    MESSAGE_SEND_DELAY: Final[float] = 1.0  # seconds
    REACTION_ADD_DELAY: Final[float] = 0.25  # seconds
    BULK_DELETE_DELAY: Final[float] = 1.0  # seconds
    USER_INFO_DELAY: Final[float] = 0.5  # seconds
    API_RETRY_DELAY: Final[float] = 2.0  # seconds
    MAX_RETRIES: Final[int] = 3

class Limits:
    """Discord API limits."""
    MAX_MESSAGE_LENGTH: Final[int] = 2000
    MAX_EMBED_TITLE: Final[int] = 256
    MAX_EMBED_DESCRIPTION: Final[int] = 4096
    MAX_EMBED_FIELDS: Final[int] = 25
    MAX_EMBED_FIELD_NAME: Final[int] = 256
    MAX_EMBED_FIELD_VALUE: Final[int] = 1024
    MAX_FILE_SIZE: Final[int] = 25 * 1024 * 1024  # 25MB
    MAX_BULK_DELETE: Final[int] = 100

class Emojis:
    """Unicode emojis for various purposes."""
    SUCCESS: Final[str] = "✅"
    ERROR: Final[str] = "❌"
    WARNING: Final[str] = "⚠️"
    INFO: Final[str] = "ℹ️"
    LOADING: Final[str] = "⏳"
    CHECKMARK: Final[str] = "✓"
    CROSSMARK: Final[str] = "✗"
    ARROW_RIGHT: Final[str] = "➡️"
    ARROW_LEFT: Final[str] = "⬅️"
    QUESTION: Final[str] = "❓"
    EXCLAMATION: Final[str] = "❗"
    STAR: Final[str] = "⭐"
    HEART: Final[str] = "❤️"
    THUMBS_UP: Final[str] = "👍"
    THUMBS_DOWN: Final[str] = "👎"
