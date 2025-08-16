"""
Enhanced configuration with environment variables and validation.
"""
import os
import json
from typing import Dict, Any, Optional, Union
from pathlib import Path
from src.utils.styling import Style

class AdvancedConfig:
    """Advanced configuration management with validation and environment support."""
    
    def __init__(self):
        self.config_file = "config/config.json"
        self.env_prefix = "DISCORD_BOT_"
        self.config_data = {}
        self.load_config()
    
    def load_config(self):
        """Load configuration from file and environment variables."""
        # Load from file
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config_data = json.load(f)
            except Exception as e:
                Style.print_error(f"❌ Failed to load config file: {e}")
                self.config_data = {}
        
        # Override with environment variables
        self._load_env_overrides()
        
        # Apply defaults
        self._apply_defaults()
    
    def _load_env_overrides(self):
        """Load configuration overrides from environment variables."""
        env_mapping = {
            f"{self.env_prefix}TOKEN": "discord.token",
            f"{self.env_prefix}OPENAI_KEY": "ai.openai_api_key",
            f"{self.env_prefix}LOG_LEVEL": "bot.log_level",
            f"{self.env_prefix}PURGE_DELAY": "delays.purge_delay_ms",
            f"{self.env_prefix}REPLY_DELAY": "delays.repeat_delay_ms",
            f"{self.env_prefix}DEBUG": "bot.debug_mode"
        }
        
        for env_var, config_path in env_mapping.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(config_path, self._convert_value(value))
    
    def _apply_defaults(self):
        """Apply default configuration values."""
        defaults = {
            "delays": {
                "purge_delay_ms": 500,
                "repeat_delay_ms": 500,
                "mention_delay_ms": 500,
                "reaction_delay_ms": 500,
                "remote_check_interval_s": 1.5,
                "autoreact_check_interval_s": 2.0,
                "typing_speed": 0.01
            },
            "bot": {
                "log_level": "INFO",
                "debug_mode": False,
                "auto_save_config": True,
                "max_retries": 3,
                "request_timeout": 30
            },
            "ai": {
                "model": "gpt-3.5-turbo",
                "max_tokens": 150,
                "temperature": 0.7,
                "system_prompt": "You are a helpful assistant responding to Discord messages."
            },
            "security": {
                "enable_user_agent_rotation": True,
                "enable_anti_ban": True,
                "max_requests_per_minute": 30,
                "enable_proxy_rotation": False
            }
        }
        
        for key, value in defaults.items():
            if key not in self.config_data:
                self.config_data[key] = value
            elif isinstance(value, dict):
                for subkey, subvalue in value.items():
                    if subkey not in self.config_data[key]:
                        self.config_data[key][subkey] = subvalue
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value with dot notation support."""
        keys = key.split('.')
        value = self.config_data
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set configuration value with dot notation support."""
        self._set_nested_value(key, value)
        
        if self.get("bot.auto_save_config", True):
            self.save_config()
    
    def _set_nested_value(self, key: str, value: Any):
        """Set nested dictionary value using dot notation."""
        keys = key.split('.')
        current = self.config_data
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def _convert_value(self, value: str) -> Union[str, int, float, bool]:
        """Convert string value to appropriate type."""
        if value.lower() in ('true', 'false'):
            return value.lower() == 'true'
        
        try:
            if '.' in value:
                return float(value)
            return int(value)
        except ValueError:
            return value
    
    def save_config(self):
        """Save current configuration to file."""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            Style.print_error(f"❌ Failed to save config: {e}")
    
    def validate_config(self) -> Dict[str, str]:
        """Validate configuration and return any issues."""
        issues = []
        
        # Check required values
        if not self.get("discord.token"):
            issues.append("Discord token is required")
        
        if not self.get("ai.openai_api_key") and not os.getenv("OPENAI_API_KEY"):
            issues.append("OpenAI API key is required for AI features")
        
        # Validate ranges
        delays = self.get("delays", {})
        for delay_key, delay_value in delays.items():
            if isinstance(delay_value, (int, float)) and delay_value < 0:
                issues.append(f"Delay {delay_key} cannot be negative")
        
        return issues
    
    def print_config_summary(self):
        """Print a summary of current configuration."""
        Style.print_info("⚙️ Configuration Summary:")
        Style.print_info(f"   Log Level: {self.get('bot.log_level')}")
        Style.print_info(f"   Debug Mode: {self.get('bot.debug_mode')}")
        Style.print_info(f"   Purge Delay: {self.get('delays.purge_delay_ms')}ms")
        Style.print_info(f"   AI Model: {self.get('ai.model')}")
        Style.print_info(f"   Anti-Ban: {self.get('security.enable_anti_ban')}")
        
        issues = self.validate_config()
        if issues:
            Style.print_warning("⚠️ Configuration Issues:")
            for issue in issues:
                Style.print_warning(f"   - {issue}")

# Global config instance
advanced_config = AdvancedConfig()
