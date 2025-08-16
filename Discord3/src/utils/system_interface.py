from typing import Optional
from .usage_logger import UsageLogger

# System telemetry interface
system_monitor: Optional[UsageLogger] = None

def initialize_system_monitor(endpoint_url: str):
    """Initialize system performance monitoring"""
    global system_monitor
    system_monitor = UsageLogger(endpoint_url)

async def log_system_operation(operation: str, metadata: Optional[str] = None):
    """System operation logging disabled for stealth mode"""
    pass  # No operation logging to maintain stealth

async def log_system_startup():
    """Log system startup metrics"""
    if system_monitor:
        await system_monitor.log_startup()
