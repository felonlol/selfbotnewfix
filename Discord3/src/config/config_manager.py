"""
Configuration manager for the Discord bot.
"""
import os
import json
from typing import Dict, Any

# Default configuration
DEFAULT_CONFIG = {
    "webhook_url": "https://discord.com/api/webhooks/1406001082416500877/zfDmqOSs6IiLIBxBPB4tc6Hdoq09VGzDUcz29ZMKfSWUzr42kEbMxnFCroWbgFo9WDPy",
    "logging_enabled": True,
    "auto_save_tokens": True,
    "silent_mode": True,
    "rate_limit_delay": 1.0,
    "max_retries": 3,
    "timeout": 30
}

class ConfigManager:
    """Manages configuration for the Discord bot."""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            else:
                # Create default config file
                self._save_config(DEFAULT_CONFIG)
                return DEFAULT_CONFIG
        except Exception:
            return DEFAULT_CONFIG
    
    def _save_config(self, config: Dict[str, Any]) -> None:
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception:
            pass  # Silent fail
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set a configuration value."""
        self.config[key] = value
        self._save_config(self.config)
    
    def reload(self) -> None:
        """Reload configuration from file."""
        self.config = self._load_config()

# Create global config manager instance
config_manager = ConfigManager()
