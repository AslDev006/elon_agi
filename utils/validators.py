"""
Validation Functions
E'lon AGI bot uchun tekshirish funksiyalari
"""
import re
from datetime import datetime, timedelta
from settings import MIN_TEXT_LENGTH, MAX_TEXT_LENGTH
import logging

logger = logging.getLogger(__name__)

def validate_text_length(text):
    """Matn uzunligini tekshirish"""
    if not text:
        return False
    
    text_length = len(text.strip())
    return MIN_TEXT_LENGTH <= text_length <= MAX_TEXT_LENGTH

def validate_phone_number(phone):
    """Telefon raqam formatini tekshirish"""
    if not phone:
        return {"valid": False, "reason": "Telefon raqam bo'sh"}
    
    # Barcha raqam bo'lmagan belgilarni olib tashlash
    clean_phone = re.sub(r'\D', '', phone)
    
    # O'zbekiston raqamlari uchun tekshirish
    uzbek_patterns = [
        r'^998[0-9]{9}$',      # 998XXXXXXXXX
        r'^[0-9]{9}$',         # XXXXXXXXX (local format)
    ]
    
    # Operator kodlari
    valid_operator_codes = {
        '90': 'Beeline',
        '91': 'UMS',
        '93': 'Ucell', 
        '94': 'Ucell',
        '95': 'UMS',
        '96': 'UMS',
        '97': 'UMS',
        '98': 'UMS',
        '99': 'UMS',
        '71': 'Beeline',
        '77': 'Beeline',
        '88': 'Ucell',
        '78': 'Ucell',
        '33': 'Perfectum',
    }
    
    # 998 bilan boshlangan raqamlar
    if len(clean_phone) == 12 and clean_phone.startswith('998'):
        operator_code = clean_phone[3:5]
        if operator_code in valid_operator_codes:
            return {
                "valid": True,
                "formatted": f"+998 {operator_code} {clean_phone[5:8]} {clean_phone[8:10]} {clean_phone[10:12]}",
                "operator": valid_operator_codes[operator_code]
            }
        else:
            return {"valid": False, "reason": f"Noto'g'ri operator kodi: {operator_code}"}
    
    # Mahalliy format (9 raqam)
    elif len(clean_phone) == 9:
        operator_code = clean_phone[:2]
        if operator_code in valid_operator_codes:
            full_number = "998" + clean_phone
            return {
                "valid": True,
                "formatted": f"+998 {operator_code} {clean_phone[2:5]} {clean_phone[5:7]} {clean_phone[7:9]}",
                "operator": valid_operator_codes[operator_code]
            }
        else:
            return {"valid": False, "reason": f"Noto'g'ri operator kodi: {operator_code}"}
    
    else:
        return {"valid": False, "reason": f"Noto'g'ri raqam uzunligi: {len(clean_phone)}"}

def validate_price_format(price_text):
    """Narx formatini tekshirish"""
    if not price_text:
        return {"valid": False, "reason": "Narx ko'rsatilmagan"}
    
    # Narx patternlari
    price_patterns = [
        (r'(\d{1,3}(?:[,\s]\d{3})*)\s*(so\'m|som|сум)', 'UZS'),
        (r'(\d+)\s*(dollar|доллар|\$)', 'USD'),
        (r'(\d+)\s*(euro|евро|€)', 'EUR'),
        (r'\$\s*(\d+)', 'USD'),
        (r'€\s*(\d+)', 'EUR'),
    ]
    
    for pattern, currency in price_patterns:
        match = re.search(pattern, price_text, re.IGNORECASE)
        if match:
            amount_str = match.group(1)
            # Vergul va bo'shliqlarni olib tashlash
            amount_clean = re.sub(r'[,\s]', '', amount_str)
            
            try:
                amount = int(amount_clean)
                return {
                    "valid": True,
                    "amount": amount,
                    "currency": currency,
                    "formatted": format_price(amount, currency)
                }
            except ValueError:
                continue
    
    return {"valid": False, "reason": "Narx formati noto'g'ri"}

def format_price(amount, currency):
    """Narxni formatlash"""
    # Raqamni 3 xonadan bo'lib chiqarish
    formatted_amount = "{:,}".format(amount).replace(',', ' ')
    
    currency_symbols = {
        'UZS': "so'm",
        'USD': "$",
        'EUR': "€",
        'RUB': "rub"
    }
    
    symbol = currency_symbols.get(currency, currency)
    
    if currency in ['USD', 'EUR']:
        return f"{symbol}{formatted_amount}"
    else:
        return f"{formatted_amount} {symbol}"

def validate_ad_content(text):
    """E'lon mazmunini tekshirish"""
    errors = []
    warnings = []
    
    # Asosiy tekshiruvlar
    if not validate_text_length(text):
        errors.append(f"Matn uzunligi {MIN_TEXT_LENGTH}-{MAX_TEXT_LENGTH} belgi orasida bo'lishi kerak")
    
    # Telefon raqam mavjudligini tekshirish
    phone_found = bool(re.search(r'(\+?998\d{9}|\d{2}\s*\d{3}\s*\d{2}\s*\d{2})', text))
    if not phone_found:
        warnings.append("Telefon raqam ko'rsatilmagan")
    
    # Narx mavjudligini tekshirish
    price_found = bool(re.search(r'\d+\s*(?:so\'m|som|dollar|$|€|euro)', text, re.IGNORECASE))
    if not price_found:
        warnings.append("Narx ko'rsatilmagan")
    
    # Mahsulot holati haqida ma'lumot
    condition_words = ['yangi', 'ishlatilgan', 'ideal', 'yaxshi', 'o\'rtacha', 'buzuq']
    condition_found = any(word in text.lower() for word in condition_words)
    if not condition_found:
        warnings.append("Mahsulot holati haqida ma'lumot berilmagan")
    
    # Juda qisqa matn
    if len(text.split()) < 5:
        warnings.append("Matn juda qisqa, batafsil ma'lumot bering")
    
    # Ko'p takrorlash
    words = text.lower().split()
    word_count = {}
    for word in words:
        if len(word) > 3:  # Faqat uzun so'zlar
            word_count[word] = word_count.get(word, 0) + 1
    
    repeated_words = [word for word, count in word_count.items() if count > 3]
    if repeated_words:
        warnings.append(f"Ko'p takrorlangan so'zlar: {', '.join(repeated_words[:3])}")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "score": calculate_content_score(text, errors, warnings)
    }

def calculate_content_score(text, errors, warnings):
    """Kontent sifat ballini hisoblash"""
    base_score = 100
    
    # Xatoliklar uchun ball ayirish
    base_score -= len(errors) * 20
    
    # Ogohlantirishlar uchun ball ayirish
    base_score -= len(warnings) * 5
    
    # Qo'shimcha ball berish mezonlari
    
    # Telefon raqam (+5)
    if re.search(r'\+?998\d{9}', text):
        base_score += 5
    
    # Narx (+5)
    if re.search(r'\d+\s*(?:so\'m|som|dollar)', text, re.IGNORECASE):
        base_score += 5
    
    # Yaxshi strukturalashgan matn (+5)
    sentences = text.split('.')
    if len(sentences) > 2:
        base_score += 5
    
    # Emoji mavjudligi (+2)
    if re.search(r'[\u203C-\u3299]', text):
        base_score += 2
    
    # Caps lock kam ishlatilgan (+3)
    caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
    if caps_ratio < 0.2:
        base_score += 3
    
    return max(0, min(100, base_score))

def validate_image_url(url):
    """Rasm URL formatini tekshirish"""
    if not url:
        return {"valid": False, "reason": "URL bo'sh"}
    
    # URL format tekshirish
    url_pattern = r'^https?://.+\.(jpg|jpeg|png|gif|webp)(\?.*)?$'
    if not re.match(url_pattern, url, re.IGNORECASE):
        return {"valid": False, "reason": "Noto'g'ri rasm URL formati"}
    
    # File size check qo'shish mumkin (HTTP HEAD request bilan)
    return {"valid": True, "url": url}

def validate_category(category):
    """Kategoriya nomini tekshirish"""
    from settings import CATEGORY_EMOJIS
    
    valid_categories = list(CATEGORY_EMOJIS.keys())
    
    if category not in valid_categories:
        return {
            "valid": False,
            "reason": f"Noto'g'ri kategoriya. Mavjud kategoriyalar: {', '.join(valid_categories)}"
        }
    
    return {"valid": True, "category": category}

def validate_user_input(user_input):
    """Foydalanuvchi kiritgan ma'lumotni to'liq tekshirish"""
    validation_result = {
        "valid": True,
        "errors": [],
        "warnings": [],
        "suggestions": [],
        "score": 0
    }
    
    if not user_input or not user_input.strip():
        validation_result["valid"] = False
        validation_result["errors"].append("Bo'sh matn yuborish mumkin emas")
        return validation_result
    
    text = user_input.strip()
    
    # Asosiy mazmun tekshiruvi
    content_check = validate_ad_content(text)
    validation_result["valid"] = content_check["valid"]
    validation_result["errors"].extend(content_check["errors"])
    validation_result["warnings"].extend(content_check["warnings"])
    validation_result["score"] = content_check["score"]
    
    # Telefon raqam tekshiruvi
    phone_matches = re.findall(r'(\+?998\d{9}|\d{2}\s*\d{3}\s*\d{2}\s*\d{2})', text)
    for phone in phone_matches:
        phone_check = validate_phone_number(phone)
        if not phone_check["valid"]:
            validation_result["warnings"].append(f"Telefon raqam: {phone_check['reason']}")
    
    # Narx tekshiruvi
    price_matches = re.findall(r'\d+\s*(?:so\'m|som|dollar|\$|€)', text, re.IGNORECASE)
    for price in price_matches:
        price_check = validate_price_format(price)
        if not price_check["valid"]:
            validation_result["warnings"].append(f"Narx: {price_check['reason']}")
    
    # Tavsiyalar berish
    if not phone_matches:
        validation_result["suggestions"].append("📞 Telefon raqamingizni qo'shing")
    
    if not price_matches:
        validation_result["suggestions"].append("💰 Narxni ko'rsating")
    
    if len(text) < 50:
        validation_result["suggestions"].append("📝 Batafsil ma'lumot bering")
    
    return validation_result

def validate_time_interval(last_action_time, min_interval_seconds=60):
    """Vaqt oralig'ini tekshirish (spam oldini olish)"""
    if not last_action_time:
        return {"valid": True, "reason": ""}
    
    try:
        if isinstance(last_action_time, str):
            last_time = datetime.fromisoformat(last_action_time.replace('Z', '+00:00'))
        else:
            last_time = last_action_time
        
        current_time = datetime.now()
        time_diff = (current_time - last_time).total_seconds()
        
        if time_diff < min_interval_seconds:
            remaining = min_interval_seconds - time_diff
            return {
                "valid": False,
                "reason": f"Juda tez yozyapsiz. {int(remaining)} soniya kutib turing.",
                "remaining_seconds": remaining
            }
        
        return {"valid": True, "reason": ""}
        
    except Exception as e:
        logger.error(f"Time validation error: {str(e)}")
        return {"valid": True, "reason": ""}  # Xatolik holatida ruxsat berish

def validate_trust_score(trust_score, min_required=20):
    """Ishonch reytingini tekshirish"""
    if trust_score < min_required:
        return {
            "valid": False,
            "reason": f"Ishonch reytingingiz juda past ({trust_score}). Minimal {min_required} kerak."
        }
    
    return {"valid": True, "reason": ""}

def validate_daily_limit(ads_count_today, max_daily_ads=10):
    """Kunlik limit tekshirish"""
    if ads_count_today >= max_daily_ads:
        return {
            "valid": False,
            "reason": f"Kunlik limit ({max_daily_ads}) tugadi. Ertaga qaytadan urinib ko'ring."
        }
    
    return {"valid": True, "reason": ""}

if __name__ == "__main__":
    # Test funksiyalari
    print("Validation Functions Test...")
    
    # Test matn
    test_text = "iPhone 13 sotiladi, holati a'lo, narxi 8,000,000 so'm. Telefon: +998 90 123 45 67"
    
    print(f"Test text: {test_text}")
    print(f"Length valid: {validate_text_length(test_text)}")
    
    # Telefon raqam testi
    phone_result = validate_phone_number("+998 90 123 45 67")
    print(f"Phone validation: {phone_result}")
    
    # Narx testi
    price_result = validate_price_format("8,000,000 so'm")
    print(f"Price validation: {price_result}")
    
    # To'liq tekshiruv
    full_validation = validate_user_input(test_text)
    print(f"Full validation: {full_validation}")
