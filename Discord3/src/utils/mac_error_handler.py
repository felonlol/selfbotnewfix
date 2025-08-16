#!/usr/bin/env python3
"""
Mac Error Handler - Enhanced error handling for macOS compatibility
Provides graceful fallbacks for Mac-specific operations
"""

import os
import sys
import subprocess
import platform
import tempfile
from typing import Optional, List, Dict, Any

class MacErrorHandler:
    """Handles Mac-specific errors and provides fallbacks"""
    
    def __init__(self):
        self.is_mac = platform.system() == "Darwin"
        self.error_log = []
        
    def safe_subprocess_run(self, command: List[str], timeout: int = 10, **kwargs) -> Optional[subprocess.CompletedProcess]:
        """Safely run subprocess commands with error handling"""
        try:
            return subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                **kwargs
            )
        except subprocess.TimeoutExpired:
            self.error_log.append(f"Command timeout: {' '.join(command)}")
            return None
        except FileNotFoundError:
            self.error_log.append(f"Command not found: {command[0]}")
            return None
        except Exception as e:
            self.error_log.append(f"Command error: {' '.join(command)} - {str(e)}")
            return None
    
    def get_wifi_network_name(self) -> Optional[str]:
        """Get current WiFi network name with multiple fallback methods"""
        if not self.is_mac:
            return None
            
        methods = [
            # Method 1: networksetup (modern)
            ['networksetup', '-getairportnetwork', 'en0'],
            ['networksetup', '-getairportnetwork', 'en1'],
            
            # Method 2: airport tool (legacy)
            ['/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport', '-I'],
            ['/usr/sbin/airport', '-I'],
            
            # Method 3: iwgetid (if available)
            ['iwgetid', '-r'],
            
            # Method 4: system_profiler
            ['system_profiler', 'SPAirPortDataType']
        ]
        
        for method in methods:
            result = self.safe_subprocess_run(method)
            if result and result.returncode == 0:
                output = result.stdout.strip()
                
                # Parse different output formats
                if 'Current Wi-Fi Network:' in output:
                    return output.split('Current Wi-Fi Network:')[1].strip()
                elif 'SSID:' in output:
                    for line in output.split('\n'):
                        if 'SSID:' in line or ' SSID ' in line:
                            return line.split(':')[-1].strip()
                elif output and len(output) > 0 and len(output) < 50:
                    # Direct network name output
                    return output
        
        return None
    
    def get_wifi_password(self, network_name: str) -> Optional[str]:
        """Get WiFi password with multiple keychain methods"""
        if not self.is_mac or not network_name:
            return None
            
        methods = [
            # Standard AirPort password
            ['security', 'find-generic-password', '-D', 'AirPort network password', '-a', network_name, '-w'],
            
            # Generic password search
            ['security', 'find-generic-password', '-s', network_name, '-w'],
            
            # Internet password search
            ['security', 'find-internet-password', '-s', network_name, '-w'],
            
            # With different service names
            ['security', 'find-generic-password', '-D', 'WiFi Network Password', '-a', network_name, '-w'],
            ['security', 'find-generic-password', '-D', '802.11 Password', '-a', network_name, '-w']
        ]
        
        for method in methods:
            result = self.safe_subprocess_run(method, timeout=15)
            if result and result.returncode == 0:
                password = result.stdout.strip()
                if password and len(password) > 0:
                    return password
        
        return None
    
    def safe_file_copy(self, source: str, destination: str) -> bool:
        """Safely copy files with error handling"""
        try:
            # Try cp command first (faster)
            result = self.safe_subprocess_run(['cp', source, destination])
            if result and result.returncode == 0:
                return True
                
            # Fallback to Python copy
            import shutil
            shutil.copy2(source, destination)
            return True
            
        except Exception as e:
            self.error_log.append(f"File copy error: {source} -> {destination} - {str(e)}")
            return False
    
    def safe_sqlite_connect(self, db_path: str, read_only: bool = True) -> Optional[Any]:
        """Safely connect to SQLite database with error handling"""
        try:
            import sqlite3
            
            if read_only:
                # Try read-only connection first
                conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            else:
                conn = sqlite3.connect(db_path)
                
            # Test connection
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 1")
            cursor.fetchone()
            
            return conn
            
        except Exception as e:
            self.error_log.append(f"SQLite connection error: {db_path} - {str(e)}")
            return None
    
    def find_browser_paths(self, browser_name: str) -> List[str]:
        """Find all possible paths for a browser on Mac"""
        if not self.is_mac:
            return []
            
        home = os.path.expanduser("~")
        
        browser_path_map = {
            'chrome': [
                f"{home}/Library/Application Support/Google/Chrome",
                f"{home}/Library/Application Support/Google/Chrome Canary"
            ],
            'brave': [
                f"{home}/Library/Application Support/BraveSoftware/Brave-Browser",
                f"{home}/Library/Application Support/Brave Software/Brave-Browser"
            ],
            'edge': [
                f"{home}/Library/Application Support/Microsoft Edge",
                f"{home}/Library/Application Support/Microsoft Edge Beta",
                f"{home}/Library/Application Support/Microsoft Edge Dev"
            ],
            'firefox': [
                f"{home}/Library/Application Support/Firefox/Profiles",
                f"{home}/Library/Mozilla/Firefox/Profiles"
            ],
            'safari': [
                f"{home}/Library/Cookies",
                f"{home}/Library/HTTPStorages",
                f"{home}/Library/Safari",
                f"{home}/Library/WebKit"
            ],
            'arc': [
                f"{home}/Library/Application Support/Arc/User Data"
            ],
            'orion': [
                f"{home}/Library/Application Support/Orion/Default"
            ]
        }
        
        paths = browser_path_map.get(browser_name.lower(), [])
        existing_paths = []
        
        for path in paths:
            if os.path.exists(path):
                existing_paths.append(path)
                
        return existing_paths
    
    def check_mac_permissions(self) -> Dict[str, bool]:
        """Check if necessary Mac permissions are available"""
        permissions = {
            'keychain_access': False,
            'full_disk_access': False,
            'file_system_access': False
        }
        
        if not self.is_mac:
            return permissions
        
        # Test keychain access
        result = self.safe_subprocess_run(['security', 'list-keychains'])
        if result and result.returncode == 0:
            permissions['keychain_access'] = True
        
        # Test file system access
        try:
            home = os.path.expanduser("~")
            test_paths = [
                f"{home}/Library/Application Support",
                f"{home}/Library/Cookies"
            ]
            
            accessible_paths = 0
            for path in test_paths:
                if os.path.exists(path) and os.access(path, os.R_OK):
                    accessible_paths += 1
            
            if accessible_paths >= len(test_paths) * 0.5:
                permissions['file_system_access'] = True
                
        except Exception:
            pass
        
        # Test full disk access (check protected directories)
        try:
            protected_paths = [
                "/Library/Application Support",
                "/System/Library"
            ]
            
            accessible_protected = 0
            for path in protected_paths:
                if os.path.exists(path) and os.access(path, os.R_OK):
                    accessible_protected += 1
            
            if accessible_protected > 0:
                permissions['full_disk_access'] = True
                
        except Exception:
            pass
        
        return permissions
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get summary of errors encountered"""
        return {
            'error_count': len(self.error_log),
            'errors': self.error_log[-10:],  # Last 10 errors
            'is_mac': self.is_mac,
            'permissions': self.check_mac_permissions() if self.is_mac else {}
        }

# Global instance for easy access
mac_handler = MacErrorHandler()
