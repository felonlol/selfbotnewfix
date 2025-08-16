"""
Professional logging configuration for the Discord bot.
"""
import logging
import logging.handlers
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output."""
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record):
        if hasattr(record, 'levelname'):
            color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
            record.levelname = f"{color}{record.levelname}{self.COLORS['RESET']}"
        return super().format(record)

class LoggerSetup:
    """Setup and configure logging for the application."""
    
    @staticmethod
    def setup_logging(
        log_level: str = "INFO",
        log_dir: str = "logs",
        console_output: bool = True,
        file_output: bool = True,
        max_bytes: int = 10 * 1024 * 1024,  # 10MB
        backup_count: int = 5
    ) -> logging.Logger:
        """
        Setup comprehensive logging configuration.
        
        Args:
            log_level: Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_dir: Directory to store log files
            console_output: Enable console logging
            file_output: Enable file logging
            max_bytes: Maximum size per log file
            backup_count: Number of backup log files to keep
        
        Returns:
            Configured logger instance
        """
        # Create logs directory
        Path(log_dir).mkdir(exist_ok=True)
        
        # Create logger
        logger = logging.getLogger('discord_bot')
        logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear existing handlers
        logger.handlers.clear()
        
        # Console handler
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            console_formatter = ColoredFormatter(
                '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
                datefmt='%H:%M:%S'
            )
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)
        
        # File handlers
        if file_output:
            # Main log file (rotating)
            main_log_file = os.path.join(log_dir, 'discord_bot.log')
            file_handler = logging.handlers.RotatingFileHandler(
                main_log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_formatter = logging.Formatter(
                '%(asctime)s | %(levelname)s | %(name)s:%(lineno)d | %(funcName)s() | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
            
            # Error log file (errors only)
            error_log_file = os.path.join(log_dir, 'errors.log')
            error_handler = logging.handlers.RotatingFileHandler(
                error_log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            error_handler.setLevel(logging.ERROR)
            error_handler.setFormatter(file_formatter)
            logger.addHandler(error_handler)
        
        # Set third-party library log levels
        logging.getLogger('aiohttp').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.ERROR)
        logging.getLogger('urllib3.connectionpool').setLevel(logging.ERROR)
        logging.getLogger('urllib3.connection').setLevel(logging.ERROR)
        
        logger.info("Logging system initialized")
        return logger
    
    @staticmethod
    def log_crash(exception: Exception, logger: Optional[logging.Logger] = None) -> None:
        """Log crash information with full traceback."""
        if logger is None:
            logger = logging.getLogger('discord_bot')
        
        import traceback
        crash_info = {
            'timestamp': datetime.now().isoformat(),
            'exception_type': type(exception).__name__,
            'exception_message': str(exception),
            'traceback': traceback.format_exc()
        }
        
        logger.critical(f"CRASH DETECTED: {crash_info['exception_type']}: {crash_info['exception_message']}")
        logger.critical(f"Full traceback:\n{crash_info['traceback']}")
        
        # Also write to separate crash log
        crash_log_path = Path("logs/crash_log.txt")
        crash_log_path.parent.mkdir(exist_ok=True)
        
        try:
            with open(crash_log_path, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*80}\n")
                f.write(f"CRASH REPORT - {crash_info['timestamp']}\n")
                f.write(f"{'='*80}\n")
                f.write(f"Exception: {crash_info['exception_type']}\n")
                f.write(f"Message: {crash_info['exception_message']}\n")
                f.write(f"Traceback:\n{crash_info['traceback']}\n")
        except Exception as e:
            logger.error(f"Failed to write crash log: {e}")

# Create default logger instance
logger = LoggerSetup.setup_logging()
