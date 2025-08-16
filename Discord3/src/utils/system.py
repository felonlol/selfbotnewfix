"""
This module contains system-level utility functions.
"""
import os
import sys
import traceback
from datetime import datetime

# Platform-specific imports for "press any key"
try:
    # Windows
    import msvcrt
except ImportError:
    # Unix-like (Linux, macOS)
    import tty
    import termios

from src.utils.styling import Style

def press_any_key_to_continue(message: str = "Press any key to continue..."):
    """Waits for a single keypress from the user."""
    print(f"\n{Style.Color.BRIGHT_BLACK}{message}{Style.Color.RESET}", end='', flush=True)
    try:
        if os.name == 'nt':
            msvcrt.getch()
        else:
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    except Exception as e:
        # Fallback to standard input if special terminal modes fail
        print(f"\n[INFO] Fallback to standard input due to: {e}")
        input()
    print() # Move to the next line after keypress

def log_crash(e: Exception):
    """Logs a crash to a file."""
    log_file = "crash_log.txt"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"--- CRASH LOG: {timestamp} ---\n")
        f.write(f"Error: {e}\n")
        traceback.print_exc(file=f)
        f.write("--- END OF LOG ---\n\n")
    Style.print_error(f"A critical error occurred. Details have been saved to {log_file}")
