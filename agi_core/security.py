"""
Advanced Security Module
Real-time threat detection and user behavior analysis
"""
import re
import time
import logging
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

class SecurityManager:
    """Advanced security and anti-abuse system"""
    
    def __init__(self):
        # User activity tracking
        self.user_messages = defaultdict(deque)
        self.user_violations = defaultdict(int)
        self.blocked_users = set()
        
        # Rate limiting
        self.rate_limits = {
            'messages_per_minute': 10,
            'violations_threshold': 3,
            'cooldown_minutes': 30
        }
        
        # Suspicious patterns
        self.suspicious_patterns = [
            # Bot-like behavior
            r'^.{1,3}$',  # Very short messages
            r'^\d+$',     # Only numbers (but not mixed text)
            r'^[!@#$%^&*()]+$',  # Only symbols
            # Copy-paste indicators
            r'(\b\w+\b)(\s+\1){3,}',  # Repeated words
            # Mass messaging (but exclude Uzbek phone numbers)
            r'(?!\+998\d{9})(?!\d{12,13}\s+so\'m)(\d{12,})',  # Very long numbers (exclude phones and prices)
        ]

    def check_user_security(self, user_id: int, text: str) -> dict:
        """Comprehensive user security check"""
        current_time = time.time()
        
        # Rate limiting check
        rate_check = self._check_rate_limit(user_id, current_time)
        if not rate_check['allowed']:
            return rate_check
        
        # Blocked user check
        if user_id in self.blocked_users:
            return {
                'allowed': False,
                'reason': "❌ Foydalanuvchi bloklangan",
                'action': 'blocked'
            }
        
        # Suspicious behavior detection
        suspicious_check = self._detect_suspicious_behavior(user_id, text)
        if not suspicious_check['allowed']:
            return suspicious_check
        
        # Track message
        self._track_user_message(user_id, text, current_time)
        
        return {'allowed': True, 'reason': 'OK'}

    def _check_rate_limit(self, user_id: int, current_time: float) -> dict:
        """Check if user exceeds rate limits"""
        user_msgs = self.user_messages[user_id]
        
        # Remove old messages (older than 1 minute)
        while user_msgs and current_time - user_msgs[0]['time'] > 60:
            user_msgs.popleft()
        
        # Check rate limit
        if len(user_msgs) >= self.rate_limits['messages_per_minute']:
            self._add_violation(user_id, "Rate limit exceeded")
            return {
                'allowed': False,
                'reason': "❌ Juda ko'p xabar! 1 daqiqa kuting.",
                'action': 'rate_limit'
            }
        
        return {'allowed': True}

    def _detect_suspicious_behavior(self, user_id: int, text: str) -> dict:
        """Detect suspicious user behavior with smart phone detection"""
        # Allow Uzbek phone numbers
        if re.search(r'\+998\d{9}', text) or re.search(r'998\d{9}', text):
            return {'allowed': True}  # Phone numbers are OK
        
        # Allow price formats
        if re.search(r'\d+\s+(so\'m|som|dollar|usd)', text, re.IGNORECASE):
            return {'allowed': True}  # Prices are OK
            
        # Check for bot-like patterns
        for pattern in self.suspicious_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                # Don't flag if text contains normal ad content
                if any(word in text.lower() for word in ['sotaman', 'sotiladi', 'narx', 'so\'m', 'holatda', 'iphone', 'samsung']):
                    continue
                    
                self._add_violation(user_id, f"Suspicious pattern: {pattern}")
                return {
                    'allowed': False,
                    'reason': "❌ Shubhali faollik aniqlandi",
                    'action': 'suspicious'
                }
        
        # Check message similarity (copy-paste detection) - but allow "Tugadi"
        if text.lower() not in ['tugadi', 'tugadi!', 'done']:
            user_msgs = self.user_messages[user_id]
            if len(user_msgs) >= 3:
                recent_texts = [msg['text'] for msg in list(user_msgs)[-3:]]
                if len(set(recent_texts)) == 1:  # All messages identical
                    self._add_violation(user_id, "Identical messages")
                    return {
                        'allowed': False,
                        'reason': "❌ Bir xil xabarlar aniqlandi (SPAM)",
                        'action': 'spam'
                    }
        
        return {'allowed': True}

    def _track_user_message(self, user_id: int, text: str, timestamp: float):
        """Track user message for analysis"""
        self.user_messages[user_id].append({
            'text': text,
            'time': timestamp,
            'length': len(text)
        })
        
        # Keep only last 50 messages per user
        if len(self.user_messages[user_id]) > 50:
            self.user_messages[user_id].popleft()

    def _add_violation(self, user_id: int, reason: str):
        """Add security violation for user"""
        self.user_violations[user_id] += 1
        logger.warning(f"🚨 Security violation for user {user_id}: {reason}")
        
        # Auto-block after threshold
        if self.user_violations[user_id] >= self.rate_limits['violations_threshold']:
            self.blocked_users.add(user_id)
            logger.error(f"🔒 User {user_id} auto-blocked after {self.user_violations[user_id]} violations")

    def reset_user_violations(self, user_id: int):
        """Reset violations for user (admin function)"""
        if user_id in self.user_violations:
            del self.user_violations[user_id]
        if user_id in self.blocked_users:
            self.blocked_users.remove(user_id)
        logger.info(f"✅ Violations reset for user {user_id}")

    def get_user_stats(self, user_id: int) -> dict:
        """Get user security statistics"""
        return {
            'violations': self.user_violations.get(user_id, 0),
            'blocked': user_id in self.blocked_users,
            'message_count': len(self.user_messages.get(user_id, [])),
            'recent_activity': list(self.user_messages.get(user_id, []))[-5:]
        }

    def get_security_report(self) -> dict:
        """Get overall security report"""
        return {
            'total_users_tracked': len(self.user_messages),
            'blocked_users': len(self.blocked_users),
            'total_violations': sum(self.user_violations.values()),
            'high_risk_users': [uid for uid, violations in self.user_violations.items() if violations >= 2]
        }

# Global security manager
security_manager = SecurityManager()