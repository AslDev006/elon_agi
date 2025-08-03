"""
Helper Functions
E'lon AGI bot uchun yordamchi funksiyalar
"""
import re
import random
import string
import hashlib
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def generate_ad_id(length=12):
    """E'lon uchun noyob ID yaratish"""
    timestamp = str(int(datetime.now().timestamp()))
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"AD{timestamp[-6:]}{random_part}"

def escape_markdown(text):
    """Markdown belgalarini escape qilish"""
    # Telegram Markdown v2 uchun zarur belgilar
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    
    return text

def clean_text(text):
    """Matnni tozalash"""
    if not text:
        return ""
    
    # Ortiqcha bo'shliqlarni olib tashlash
    text = re.sub(r'\s+', ' ', text).strip()
    
    # HTML taglarni olib tashlash
    text = re.sub(r'<[^>]+>', '', text)
    
    # URL larni tozalash (ixtiyoriy)
    # text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    
    return text.strip()

def extract_phone_numbers(text):
    """Matndan telefon raqamlarini ajratib olish"""
    # O'zbekiston telefon raqamlari uchun pattern
    phone_patterns = [
        r'\+998\s*\d{2}\s*\d{3}\s*\d{2}\s*\d{2}',  # +998 XX XXX XX XX
        r'998\s*\d{2}\s*\d{3}\s*\d{2}\s*\d{2}',    # 998 XX XXX XX XX
        r'\d{2}\s*\d{3}\s*\d{2}\s*\d{2}',          # XX XXX XX XX
        r'\+998\d{9}',                              # +998XXXXXXXXX
        r'998\d{9}',                                # 998XXXXXXXXX
    ]
    
    phone_numbers = []
    for pattern in phone_patterns:
        matches = re.findall(pattern, text)
        phone_numbers.extend(matches)
    
    # Dublikatlarni olib tashlash va formatlash
    unique_phones = []
    for phone in phone_numbers:
        # Raqamlarni tozalash
        clean_phone = re.sub(r'\D', '', phone)
        
        # 998 bilan boshlanmagan raqamlarni to'g'rilash
        if len(clean_phone) == 9 and not clean_phone.startswith('998'):
            clean_phone = '998' + clean_phone
        
        # To'g'ri formatga keltirish
        if len(clean_phone) == 12 and clean_phone.startswith('998'):
            formatted = f"+{clean_phone[:3]} {clean_phone[3:5]} {clean_phone[5:8]} {clean_phone[8:10]} {clean_phone[10:12]}"
            if formatted not in unique_phones:
                unique_phones.append(formatted)
    
    return unique_phones

def extract_prices(text):
    """Matndan narxlarni ajratib olish"""
    # Narx patternlari
    price_patterns = [
        r'\d{1,3}(?:[,\s]\d{3})*\s*(?:so\'m|som|сум)',
        r'\d+\s*(?:dollar|доллар|\$)',
        r'\d+\s*(?:euro|евро|€)',
        r'\d+\s*(?:ruble|рубль)',
        r'\$\s*\d+',
        r'€\s*\d+',
    ]
    
    prices = []
    for pattern in price_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            prices.append({
                'text': match.group(),
                'start': match.start(),
                'end': match.end()
            })
    
    return prices

def detect_language(text):
    """Matn tilini aniqlash (oddiy usul)"""
    # Lotin alifbosi
    latin_chars = len(re.findall(r'[a-zA-Z]', text))
    
    # Kirill alifbosi
    cyrillic_chars = len(re.findall(r'[а-яё]', text, re.IGNORECASE))
    
    # O'zbek lotin harflari
    uzbek_chars = len(re.findall(r'[oʻgʻhshchqxngjzs]', text, re.IGNORECASE))
    
    total_chars = len(re.findall(r'[a-zA-Zа-яёoʻgʻhshchqxngjzs]', text, re.IGNORECASE))
    
    if total_chars == 0:
        return 'unknown'
    
    latin_ratio = latin_chars / total_chars
    cyrillic_ratio = cyrillic_chars / total_chars
    uzbek_ratio = uzbek_chars / total_chars
    
    if uzbek_ratio > 0.1 or latin_ratio > 0.6:
        return 'uzbek_latin'
    elif cyrillic_ratio > 0.6:
        return 'uzbek_cyrillic'
    else:
        return 'mixed'

def format_timestamp(timestamp, format_type='short'):
    """Vaqt belgisini formatlash"""
    try:
        if isinstance(timestamp, str):
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        else:
            dt = timestamp
        
        if format_type == 'short':
            return dt.strftime('%d.%m.%Y %H:%M')
        elif format_type == 'long':
            return dt.strftime('%d %B %Y, %H:%M:%S')
        elif format_type == 'date_only':
            return dt.strftime('%d.%m.%Y')
        elif format_type == 'time_only':
            return dt.strftime('%H:%M')
        else:
            return dt.strftime('%d.%m.%Y %H:%M')
            
    except Exception as e:
        logger.error(f"Format timestamp error: {str(e)}")
        return "Noma'lum vaqt"

def calculate_text_similarity(text1, text2):
    """Ikkita matn o'rtasidagi o'xshashlikni hisoblash"""
    try:
        # Oddiy Jaccard o'xshashlik algoritmi
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        if len(union) == 0:
            return 0.0
        
        similarity = len(intersection) / len(union)
        return round(similarity * 100, 2)
        
    except Exception as e:
        logger.error(f"Calculate similarity error: {str(e)}")
        return 0.0

def generate_hash(text):
    """Matn uchun hash yaratish"""
    return hashlib.md5(text.encode('utf-8')).hexdigest()

def truncate_text(text, max_length=100, suffix="..."):
    """Matnni qisqartirish"""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def validate_uzbek_phone(phone):
    """O'zbekiston telefon raqamini tekshirish"""
    # Raqamlarni tozalash
    clean_phone = re.sub(r'\D', '', phone)
    
    # O'zbekiston operatorlari kodlari
    valid_prefixes = [
        '99890', '99891', '99893', '99894', '99895', '99896', '99897', '99898', '99899',  # UMS
        '99871', '99877',  # Beeline
        '99888', '99878',  # Ucell
        '99833', '99897'   # Perfectum Mobile
    ]
    
    # Uzunlikni tekshirish
    if len(clean_phone) != 12:
        return False
    
    # 998 bilan boshlanishini tekshirish
    if not clean_phone.startswith('998'):
        return False
    
    # Operator kodini tekshirish
    prefix = clean_phone[:5]
    return prefix in valid_prefixes

def extract_keywords(text, min_length=3):
    """Matndan kalit so'zlarni ajratib olish"""
    # Oddiy kalit so'z ajratish
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Stop words (to'xtatish so'zlari)
    stop_words = {
        'va', 'yoki', 'bilan', 'uchun', 'sifatida', 'bo\'yicha', 'haqida',
        'dan', 'ga', 'ni', 'ning', 'da', 'lar', 'lar', 'bu', 'o\'sha',
        'men', 'sen', 'u', 'biz', 'siz', 'ular', 'the', 'and', 'or', 'in'
    }
    
    # Filterlash
    keywords = []
    for word in words:
        if len(word) >= min_length and word not in stop_words:
            if word not in keywords:  # Dublikatlarni oldini olish
                keywords.append(word)
    
    return keywords[:20]  # Maksimal 20 ta kalit so'z

def format_file_size(size_bytes):
    """Fayl hajmini formatlash"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def is_valid_url(url):
    """URL to'g'riligini tekshirish"""
    url_pattern = re.compile(
        r'^https?://'  # http:// yoki https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...yoki IP
        r'(?::\d+)?'  # ixtiyoriy port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None

def get_random_emoji(category='general'):
    """Tasodifiy emoji olish"""
    emoji_categories = {
        'general': ['😊', '👍', '✨', '🎉', '💯', '🔥', '⭐', '👌'],
        'objects': ['📦', '📱', '💻', '🎧', '📷', '⌚', '👕', '👟'],
        'vehicles': ['🚗', '🏍️', '🚲', '🚁', '✈️', '🚢', '🚂', '🚌'],
        'buildings': ['🏠', '🏢', '🏪', '🏫', '🏥', '🏨', '🏰', '🏭'],
        'nature': ['🌸', '🌺', '🌻', '🌷', '🌹', '🌱', '🌳', '🍀'],
        'food': ['🍎', '🍌', '🍕', '🍔', '🍰', '☕', '🥤', '🍜']
    }
    
    emojis = emoji_categories.get(category, emoji_categories['general'])
    return random.choice(emojis)

def create_progress_bar(current, total, length=20):
    """Progress bar yaratish"""
    if total == 0:
        return "[" + "█" * length + "]"
    
    filled_length = int(length * current // total)
    bar = "█" * filled_length + "░" * (length - filled_length)
    percent = round(100 * current / total, 1)
    
    return f"[{bar}] {percent}%"

if __name__ == "__main__":
    # Test funksiyalari
    print("Helper Functions Test...")
    
    # Test matn
    test_text = "iPhone 13 sotiladi, narxi 8,000,000 so'm. Telefon: +998 90 123 45 67"
    
    print(f"Original text: {test_text}")
    print(f"Generated ID: {generate_ad_id()}")
    print(f"Phone numbers: {extract_phone_numbers(test_text)}")
    print(f"Prices: {extract_prices(test_text)}")
    print(f"Language: {detect_language(test_text)}")
    print(f"Keywords: {extract_keywords(test_text)}")
    print(f"Text hash: {generate_hash(test_text)}")
    print(f"Truncated: {truncate_text(test_text, 50)}")
    print(f"Random emoji: {get_random_emoji('objects')}")
