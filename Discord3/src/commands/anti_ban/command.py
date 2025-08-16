"""
Anti-Ban Statistics Command
"""
from typing import List, Optional, Dict, Any
from src.commands.base import Command
from src.utils.styling import Style

class AntiBanCommand(Command):
    async def execute(self, args: List[str], is_remote: bool, message_context: Optional[Dict[str, Any]] = None):
        stats = self.controller.anti_ban.get_comprehensive_stats()
        ua_stats = self.controller.user_agent_rotator.get_rotation_stats()
        
        # Format the statistics display
        report = f"""
🛡️ ADVANCED ANTI-BAN PROTECTION STATUS 🛡️

📊 SESSION STATISTICS:
├── Session Duration: {stats['session_duration_minutes']:.1f} minutes
├── Total Requests: {stats['total_requests']}
├── Requests/Minute: {stats['requests_per_minute']:.1f}
├── Rate Limit Hits: {stats['rate_limit_hits']}
└── Suspicion Level: {stats['suspicion_level']}/10

🔄 USER AGENT ROTATION:
├── Current Agent: {ua_stats['current_user_agent'][:50]}...
├── Request Count: {ua_stats['request_count']}
├── Time Since Rotation: {ua_stats['time_since_last_rotation']:.1f}s
└── Available Agents: {ua_stats['total_agents_available']}

⚡ ACTIVITY MONITORING:
├── Current Activity Level: {stats['current_activity_level']:.1%}
├── Ban Indicators: {stats['recent_ban_indicators']} (last hour)
└── Recommendation: {stats['recommendation']}

🎯 PROTECTION FEATURES ACTIVE:
├── ✅ Smart User Agent Rotation (17 browsers)
├── ✅ Dynamic Rate Limiting Protection  
├── ✅ Human Behavior Simulation
├── ✅ Intelligent Delay Patterns
├── ✅ Browser Fingerprint Resistance
├── ✅ Natural Activity Scheduling
├── ✅ Anti-Detection Request Headers
└── ✅ Automatic Break Management

💡 TIPS:
• Keep suspicion level below 5 for optimal safety
• Bot automatically takes breaks during high activity
• Rate limiting prevents Discord API abuse
• Activity follows natural human patterns
        """
        
        if is_remote:
            await self.controller.send_message(content=f"```{report.strip()}```")
        else:
            Style.print_info("📊 Anti-Ban Protection Status:")
            print(report.strip())
