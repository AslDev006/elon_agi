"""
AGI Content Filtering System
Advanced AI-powered content moderation and validation
"""
import re
import logging

logger = logging.getLogger(__name__)

class ContentFilter:
    """Advanced content filtering with AI intelligence"""
    
    def __init__(self):
        # Forbidden content patterns
        self.forbidden_patterns = [
            # Political content
            r'\b(prezident|hukomat|siyosat|saylov|partiya|oppozitsiya)\b',
            # Illegal content
            r'\b(narkotik|qurol|pistol|avtomatk|bomba|o\'ldirish|dori|tabletkalar)\b',
            # Adult content
            r'\b(seks|jinsiy|yalang\'och|porno|fahisha|intim|erotika)\b',
            # Scam patterns
            r'\b(tez boyish|1 kunda|million dollar|garantiya 100%|kredit|qarz|investitsiya)\b',
            # Human trafficking
            r'\b(odam savdosi|qul|ishchi|yosh qiz|majburiy|xizmatkor)\b',
            # Spam patterns
            r'\b(spam|reklama|click|link|website|bitcoin|crypto|forex)\b',
            # Virus/malware
            r'\b(virus|malware|hack|crack|keygen|torrent|pirat)\b',
            # Suspicious URLs
            r'(http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+)',
            # Multiple repeated characters (spam indicator)
            r'(.)\1{4,}',

            # Multiple exclamation/question marks
            r'[!?]{3,}',
            # Fake urgency
            r'\b(tezkor|shoshiling|oxirgi|limited|muddati|tugaydi)\b',
            # Pyramid schemes
            r'\b(MLM|piramida|daromad|ishonch|natija|kafolat)\b'
        ]
        
        # Required information patterns - enhanced price detection
        self.price_patterns = [
            r'\b\d+\s*(so\'m|sum|som|dollar|\$|ming|million|mln\.?)\b',
            r'\b(narx|narch|baho|qiymat|cost)\b',
            r'\d+\s*mln\.?\s*(so\'m|som)?',  # "3 mln. so'm" or "3 mln." format
            r'\d{4,}\s*(so\'m|som)',  # Large numbers like "3000000"
            r'\d+[\.,]\d+\s*(so\'m|som|dollar|\$)',  # Decimal prices
        ]
        
        self.contact_patterns = [
            r'\+998\d{9}',
            r'\b9\d{8}\b',
            r'@\w+',
            r'\b(tel|telefon|bog\'lanish|contact)\b'
        ]
        
        self.condition_patterns = [
            r'\b(yangi|ishlatilgan|yaxshi|o\'rtacha|yomon|ideal)\s+(holat|holatda)\b',
            r'\b(kafolat|garantiya|warranty)\b'
        ]

    def is_forbidden(self, text: str) -> tuple[bool, str]:
        """Advanced content filtering with spam/virus protection"""
        text_lower = text.lower()
        
        for pattern in self.forbidden_patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                if any(word in pattern for word in ['prezident', 'siyosat', 'saylov']):
                    return True, "❌ Siyosiy mazmun taqiqlangan"
                elif any(word in pattern for word in ['narkotik', 'qurol', 'bomba', 'dori']):
                    return True, "❌ Noqonuniy/tibbiy mahsulot taqiqlangan"
                elif any(word in pattern for word in ['seks', 'jinsiy', 'porno']):
                    return True, "❌ Kattalar uchun mazmun taqiqlangan"
                elif any(word in pattern for word in ['tez boyish', 'kredit', 'investitsiya']):
                    return True, "❌ Firibgarlik/moliyaviy firibgarlik aniqlandi"
                elif any(word in pattern for word in ['odam savdosi', 'majburiy']):
                    return True, "❌ Odam savdosi belgilari aniqlandi"
                elif any(word in pattern for word in ['spam', 'reklama', 'click']):
                    return True, "❌ SPAM mazmun aniqlandi"
                elif any(word in pattern for word in ['virus', 'hack', 'crack']):
                    return True, "❌ Zararli dastur/virus aniqlandi"
                elif 'http' in pattern:
                    return True, "❌ Shubhali havola aniqlandi"
                elif r'(.)\1{4,}' in pattern:
                    return True, "❌ SPAM belgisi: takrorlanuvchi harflar"

                elif r'[!?]{3,}' in pattern:
                    return True, "❌ SPAM belgisi: ortiqcha belgilar"
                elif any(word in pattern for word in ['tezkor', 'shoshiling', 'limited']):
                    return True, "❌ Soxta shoshilinch mazmun aniqlandi"
                elif any(word in pattern for word in ['MLM', 'piramida']):
                    return True, "❌ Piramida sxemasi aniqlandi"
        
        return False, ""

    def check_completeness(self, text: str) -> dict:
        """Check if ad contains required information"""
        missing = []
        
        # Check price
        has_price = any(re.search(pattern, text, re.IGNORECASE) 
                       for pattern in self.price_patterns)
        if not has_price:
            missing.append("narx")
        
        # Check contact
        has_contact = any(re.search(pattern, text, re.IGNORECASE) 
                         for pattern in self.contact_patterns)
        if not has_contact:
            missing.append("telefon raqam")
        
        # Check condition for used items
        text_lower = text.lower()
        if any(word in text_lower for word in ['sotaman', 'sotiladi', 'arzon']):
            has_condition = any(re.search(pattern, text, re.IGNORECASE) 
                               for pattern in self.condition_patterns)
            if not has_condition:
                missing.append("mahsulot holati")
        
        return {
            'complete': len(missing) == 0,
            'missing': missing,
            'suggestions': self._get_suggestions(missing)
        }

    def _get_suggestions(self, missing: list) -> list:
        """Get suggestions for missing information"""
        suggestions = []
        
        if "narx" in missing:
            suggestions.append("💰 Mahsulot narxini ko'rsating (masalan: 2 mln so'm)")
        
        if "telefon raqam" in missing:
            suggestions.append("📞 Bog'lanish uchun telefon raqam qo'shing")
        
        if "mahsulot holati" in missing:
            suggestions.append("📋 Mahsulot holatini ko'rsating (yangi/ishlatilgan/yaxshi holatda)")
        
        return suggestions

    def validate_ad(self, text: str) -> dict:
        """Complete ad validation with advanced protection"""
        # Step 1: Anti-spam checks
        spam_check = self._check_spam_patterns(text)
        if not spam_check['valid']:
            return spam_check
        
        # Step 2: Check forbidden content
        is_forbidden, reason = self.is_forbidden(text)
        if is_forbidden:
            return {
                'valid': False,
                'reason': reason,
                'type': 'forbidden'
            }
        
        # Step 3: Virus/malware detection
        virus_check = self._check_virus_patterns(text)
        if not virus_check['valid']:
            return virus_check
        
        # Step 4: Check completeness
        completeness = self.check_completeness(text)
        if not completeness['complete']:
            return {
                'valid': False,
                'reason': "E'lon to'liq emas",
                'type': 'incomplete',
                'missing': completeness['missing'],
                'suggestions': completeness['suggestions']
            }
        
        return {
            'valid': True,
            'reason': "E'lon barcha xavfsizlik tekshiruvlaridan o'tdi"
        }

    def _check_spam_patterns(self, text: str) -> dict:
        """Advanced spam detection with smart filtering"""
        # Check text length ratio
        if len(text) > 500:
            return {'valid': False, 'reason': "❌ Juda uzun matn (SPAM)", 'type': 'spam'}
        
        # Check repeated words (but allow common words)
        words = text.split()
        word_count = {}
        common_words = {'va', 'yoki', 'uchun', 'bilan', 'dan', 'ga', 'ni', 'ning', 'da', 'ham', 'yaxshi', 'holatda', 'sotaman', 'sotiladi'}
        
        for word in words:
            word_lower = word.lower()
            if word_lower not in common_words:
                word_count[word] = word_count.get(word, 0) + 1
                if word_count[word] > 3 and len(word) > 3:
                    return {'valid': False, 'reason': "❌ Takrorlanuvchi so'zlar (SPAM)", 'type': 'spam'}
        
        # Check emoji spam
        emoji_count = len(re.findall(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]', text))
        if emoji_count > 10:
            return {'valid': False, 'reason': "❌ Juda ko'p emoji (SPAM)", 'type': 'spam'}
            
        # Smart ALL CAPS detection (exclude tech terms)
        tech_terms = ['GB', 'TB', 'MB', 'KB', 'USB', 'CPU', 'RAM', 'SSD', 'HDD', 'LCD', 'LED', 'HD', '4K', '5G', '3G', 'LTE', 'WiFi', 'GPS', 'iPhone', 'Samsung', 'Xiaomi', 'OPPO', 'VIVO', 'iOS', 'Android']
        
        # Find all caps words
        caps_words = re.findall(r'\b[A-Z]{5,}\b', text)
        for caps_word in caps_words:
            if caps_word not in tech_terms:
                return {'valid': False, 'reason': f"❌ SPAM belgisi: katta harflar ({caps_word})", 'type': 'spam'}
        
        return {'valid': True}

    def _check_virus_patterns(self, text: str) -> dict:
        """Virus and malware detection"""
        virus_indicators = [
            r'\b(download|yuklab|ol|file|fayl)\b.*\b(exe|zip|rar|apk)\b',
            r'\b(antivirus|o\'chirish|virus|delete)\b',
            r'\b(admin|root|sudo|install)\b.*\b(dastur|program)\b',
            r'\b(key|kod|serial|crack|free)\b.*\b(dastur|software)\b'
        ]
        
        for pattern in virus_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                return {'valid': False, 'reason': "❌ Zararli dastur belgilari aniqlandi", 'type': 'virus'}
        
        return {'valid': True}

# Global filter instance
content_filter = ContentFilter()