"""
AGI Aqlli Ma'lumot To'playdi
Foydalanuvchidan to'liq ma'lumot olish uchun savol-javob tizimi
"""
import re
from datetime import datetime

def analyze_ad_completeness(text, category="umumiy"):
    """SUPER AGI - Insondek chuqur tahlil va aqlli yondashuv"""
    
    # Advanced content preprocessing
    preprocessed_text = preprocess_content_for_analysis(text)
    
    # Deep category analysis with context awareness
    actual_category = smart_category_detection(preprocessed_text, category)
    
    # Context-aware completeness analysis
    analysis_result = perform_context_aware_analysis(preprocessed_text, actual_category)
    
    # Critical information assessment
    critical_assessment = assess_critical_information(preprocessed_text, actual_category)
    
    # Quality and completeness scoring
    quality_metrics = calculate_advanced_quality_metrics(
        preprocessed_text, actual_category, analysis_result
    )
    
    # Smart missing information detection
    missing_info = detect_intelligent_missing_info(
        preprocessed_text, actual_category, critical_assessment
    )
    
    return {
        "is_complete": critical_assessment['is_critically_complete'],
        "missing_info": missing_info,
        "completeness_score": quality_metrics['completeness_score'],
        "quality_rating": quality_metrics['quality_rating'], 
        "detected_category": actual_category,
        "content_insights": analysis_result.get('insights', []),
        "enhancement_opportunities": analysis_result.get('enhancements', [])
    }

def preprocess_content_for_analysis(text):
    """Tahlil uchun kontentni oldindan tayyorlash"""
    # Unicode normalization
    import unicodedata
    text = unicodedata.normalize('NFKC', text)
    
    # Basic cleanup while preserving structure
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def perform_context_aware_analysis(text, category):
    """Kontekstga oid chuqur tahlil"""
    analysis = {
        'insights': [],
        'enhancements': [],
        'content_depth': 0,
        'professional_indicators': 0
    }
    
    text_lower = text.lower()
    
    # Content depth analysis
    analysis['content_depth'] = analyze_content_depth(text)
    
    # Professional indicators
    analysis['professional_indicators'] = count_professional_indicators(text)
    
    # Generate contextual insights
    analysis['insights'] = generate_contextual_insights(text, category)
    
    # Enhancement opportunities
    analysis['enhancements'] = identify_enhancement_opportunities(text, category)
    
    return analysis

def assess_critical_information(text, category):
    """Kritik ma'lumotlarni baholash"""
    assessment = {
        'has_contact': False,
        'has_price': False,
        'has_description': False,
        'is_critically_complete': False
    }
    
    # Contact information (phone, telegram, etc.)
    contact_patterns = [
        r'(\+?998)?\s*\d{2}[\s-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}',
        r'@\w+',
        r'telegram',
        r't\.me'
    ]
    assessment['has_contact'] = any(re.search(pattern, text, re.IGNORECASE) 
                                   for pattern in contact_patterns)
    
    # Price information
    price_patterns = [
        r'\d+[\s,]*(?:so\'m|som|dollar|\$|ming|mln)',
        r'narx|price|цена',
        r'kelishiladi|договорная'
    ]
    assessment['has_price'] = any(re.search(pattern, text, re.IGNORECASE) 
                                 for pattern in price_patterns)
    
    # Meaningful description
    clean_text = text
    for pattern in contact_patterns + [r'\d+[\s,]*(?:so\'m|som|dollar|\$|ming)']:
        clean_text = re.sub(pattern, '', clean_text, flags=re.IGNORECASE)
    
    assessment['has_description'] = len(clean_text.strip()) > 15
    
    # Critical completeness: contact OR price + description
    assessment['is_critically_complete'] = (
        (assessment['has_contact'] or assessment['has_price']) 
        and assessment['has_description']
    )
    
    return assessment

def calculate_advanced_quality_metrics(text, category, analysis_result):
    """Ilg'or sifat ko'rsatkichlarini hisoblash"""
    base_score = 0
    
    # Length and detail factor
    length_factor = min(len(text) / 100, 1.0) * 30
    base_score += length_factor
    
    # Professional presentation
    professional_score = analysis_result['professional_indicators'] * 2
    base_score += min(professional_score, 25)
    
    # Content depth
    depth_score = analysis_result['content_depth'] * 0.3
    base_score += min(depth_score, 20)
    
    # Category-specific completeness
    category_score = get_category_completeness_score(text, category)
    base_score += category_score
    
    final_score = min(base_score, 100)
    
    # Quality rating based on comprehensive analysis
    if final_score >= 90:
        quality_rating = "Mukammal"
    elif final_score >= 80:
        quality_rating = "A'lo"
    elif final_score >= 65:
        quality_rating = "Yaxshi"
    elif final_score >= 45:
        quality_rating = "O'rtacha"
    else:
        quality_rating = "Yaxshilanishi kerak"
    
    return {
        'completeness_score': int(final_score),
        'quality_rating': quality_rating
    }

def detect_intelligent_missing_info(text, category, critical_assessment):
    """Aqlli yo'qotilgan ma'lumotlarni aniqlash"""
    missing = []
    
    # Only critical missing information
    if not critical_assessment['has_contact']:
        missing.append({
            "type": "telefon",
            "question": "Telefon raqamingizni yuboring",
            "suggestion": "+998 XX XXX XX XX formatida"
        })
    
    if not critical_assessment['has_price']:
        missing.append({
            "type": "narx", 
            "question": "Narxni ko'rsating",
            "suggestion": "Aniq narx yoki 'kelishiladi' deb yozing"
        })
    
    return missing

def analyze_content_depth(text):
    """Kontent chuqurligini tahlil qilish"""
    depth_score = 0
    text_lower = text.lower()
    
    # Descriptive words
    descriptive_terms = ['yangi', 'ideal', 'yaxshi', 'a\'lo', 'zo\'r', 'mukammal']
    depth_score += sum(5 for term in descriptive_terms if term in text_lower)
    
    # Technical specifications
    tech_patterns = [r'\d+gb', r'20\d{2}', r'\d+\s*(?:xona|sotix|km)']
    depth_score += sum(8 for pattern in tech_patterns if re.search(pattern, text_lower))
    
    # Detailed features
    feature_indicators = ['remont', 'mebel', 'kafolat', 'yetkazib', 'almashtirish']
    depth_score += sum(6 for indicator in feature_indicators if indicator in text_lower)
    
    return min(depth_score, 100)

def count_professional_indicators(text):
    """Professional ko'rsatkichlarni sanash"""
    indicators = 0
    text_lower = text.lower()
    
    # Professional vocabulary
    professional_terms = ['kafolat', 'garantiya', 'sertifikat', 'tekshirilgan']
    indicators += sum(1 for term in professional_terms if term in text_lower)
    
    # Proper formatting
    if re.search(r'\+998\s*\d{2}\s*\d{3}\s*\d{2}\s*\d{2}', text):
        indicators += 2
    
    # Structured information
    if len(re.findall(r'\d+', text)) >= 2:
        indicators += 1
    
    return indicators

def generate_contextual_insights(text, category):
    """Kontekstual tushunchalar yaratish"""
    insights = []
    text_lower = text.lower()
    
    # Category-specific insights
    if category == 'uy-joy':
        if 'remont' in text_lower:
            insights.append("Remont qilingan uy - qo'shimcha qiymat")
        if re.search(r'gaz|suv|elektr', text_lower):
            insights.append("Kommunal xizmatlar mavjud - yashash uchun qulay")
    
    elif category == 'avtomobil':
        if re.search(r'20(1[8-9]|2[0-4])', text):
            insights.append("Yangi model - yuqori talab")
        if 'ideal' in text_lower or 'yangi' in text_lower:
            insights.append("Yaxshi holat - tez sotilishi mumkin")
    
    # General insights
    if 'shoshilinch' in text_lower:
        insights.append("Shoshilinch sotish - kelishiladi")
    
    return insights

def identify_enhancement_opportunities(text, category):
    """Yaxshilash imkoniyatlarini aniqlash"""
    opportunities = []
    text_lower = text.lower()
    
    # General opportunities
    if len(text) < 80:
        opportunities.append("Batafsil tavsif qo'shing")
    
    # Category-specific opportunities
    if category == 'uy-joy' and not re.search(r'maktab|do\'kon|transport', text_lower):
        opportunities.append("Atrofdagi xizmatlar haqida ma'lumot qo'shing")
    
    if category == 'avtomobil' and not re.search(r'probeg|км', text_lower):
        opportunities.append("Probeg ma'lumotini ko'rsating")
    
    return opportunities

def get_category_completeness_score(text, category):
    """Kategoriya to'liqlik ballini olish"""
    score = 0
    text_lower = text.lower()
    
    category_requirements = {
        'uy-joy': [
            (r'\d+\s*(?:xona|хона)', 5),  # Xonalar soni
            (r'remont|ремонт', 3),         # Remont
            (r'gaz|suv|elektr', 4)         # Kommunal
        ],
        'avtomobil': [
            (r'20\d{2}', 5),               # Yil
            (r'probeg|\d+\s*km', 4),       # Probeg
            (r'benzin|dizel|gaz', 3)       # Yonilg'i
        ],
        'telefon': [
            (r'\d+\s*gb', 4),              # Xotira
            (r'iphone|samsung|xiaomi', 3), # Brand
            (r'yangi|ideal|yaxshi', 2)     # Holat
        ]
    }
    
    if category in category_requirements:
        for pattern, points in category_requirements[category]:
            if re.search(pattern, text_lower):
                score += points
    
    return min(score, 25)

def create_completion_prompt(text, category, missing_info):
    """To'liqsiz e'lonlar uchun AGI aqlli so'rovlar yaratish"""
    if not missing_info:
        return "✅ E'lon to'liq!"
    
    # Kategoriyaga xos approach
    category_messages = {
        'uy-joy': "🏠 **Uy-Joy e'lonini to'ldirish**",
        'avtomobil': "🚗 **Avtomobil e'lonini to'ldirish**", 
        'telefon': "📱 **Telefon e'lonini to'ldirish**",
        'elektronika': "💻 **Elektronika e'lonini to'ldirish**",
        'umumiy': "📦 **E'lonni to'ldirish**"
    }
    
    header = category_messages.get(category, "📝 **E'lonni to'ldirish**")
    
    prompt_parts = [
        f"{header}\n",
        "🧠 AGI tomonidan tahlil qilindi. Quyidagi ma'lumotlar etishmayapti:\n"
    ]
    
    # Har bir etishmayotgan ma'lumot uchun aqlli savol
    for i, info in enumerate(missing_info, 1):
        info_type = info.get('type', 'unknown')
        question = info.get('question', 'Ma\'lumot kerak')
        suggestion = info.get('suggestion', '')
        
        prompt_parts.append(f"{i}. ❓ **{question}**")
        if suggestion:
            prompt_parts.append(f"   💡 *{suggestion}*")
        prompt_parts.append("")
    
    # Kontekstual yordam
    if category == 'uy-joy':
        prompt_parts.extend([
            "🏠 **Uy-joy uchun muhim:**",
            "• Joylashuv (shahar, tuman)",
            "• Xonalar soni", 
            "• Maydon (sotix)",
            "• Kommunal xizmatlar"
        ])
    elif category == 'avtomobil':
        prompt_parts.extend([
            "🚗 **Avtomobil uchun muhim:**",
            "• Marka va model",
            "• Ishlab chiqarilgan yil",
            "• Probeg (km)",
            "• Holat va ta'mir tarixi"
        ])
    elif category == 'telefon':
        prompt_parts.extend([
            "📱 **Telefon uchun muhim:**",
            "• Brend va model",
            "• Xotira hajmi (GB)",
            "• Holat (yangi/ishlatilgan)",
            "• Komplektasiya"
        ])
    
    prompt_parts.extend([
        "",
        "✍️ **Yuqoridagi ma'lumotlarni to'ldirish uchun yangi xabar yuboring.**",
        "",
        "💡 *AGI sizning javobingizni tahlil qilib, professional formatda tayyorlaydi.*"
    ])
    
    return "\n".join(prompt_parts)

def smart_category_detection(text, suggested_category):
    """AGI aqlli kategoriya aniqlash - yangilangan versiya"""
    text_lower = text.lower()
    
    # Aniq belgilar bo'yicha kategoriya aniqlash
    category_indicators = {
        "uy-joy": [
            "uy", "xonadon", "kvartira", "ofis", "magazin", "yer", "hover",
            "xona", "qavat", "kvadrat", "m2", "sotix", "ijara", "rent",
            "bino", "villa", "bog", "dacha", "xonali", "maydoni"
        ],
        "avtomobil": [
            "mashina", "avtomobil", "moshina", "car", "lacetti", "nexia", 
            "cobalt", "spark", "matiz", "bmw", "mercedes", "toyota", "ford",
            "probeg", "km", "benzin", "dizel", "avtomat", "mexanik", "dvigatel"
        ],
        "telefon": [
            "telefon", "iphone", "samsung", "xiaomi", "huawei", "redmi",
            "galaxy", "note", "pro", "max", "plus", "gb", "sim", "smartphone"
        ],
        "elektronika": [
            "televizor", "kompyuter", "laptop", "notebook", "monitor", "printer",
            "kamera", "playstation", "xbox", "macbook", "ipad", "planshet"
        ],
        "kiyim": [
            "ko'ylak", "shimdan", "oyoq kiyim", "kiyim", "krossovka", "tufli",
            "palto", "sharf", "shapka", "sumka", "rasm", "o'lcham", "size"
        ]
    }
    
    # Har bir kategoriya uchun mos kelish darajasini hisoblash
    category_scores = {}
    for cat, indicators in category_indicators.items():
        score = sum(1 for indicator in indicators if indicator in text_lower)
        if score > 0:
            category_scores[cat] = score
    
    # Eng yuqori ball olgan kategoriyani qaytarish
    if category_scores:
        best_category = max(category_scores.items(), key=lambda x: x[1])[0]
        return best_category
    
    return suggested_category

def get_smart_checks_for_category(text, category):
    """Har bir kategoriya uchun aqlli tekshiruvlar"""
    # Asosiy tekshiruvlar - barcha kategoriyalar uchun
    base_checks = {
        "narx": check_price_info(text),
        "telefon": check_contact_info(text),
        "tavsif": check_description_quality(text)
    }
    
    # Kategoriya bo'yicha maxsus tekshiruvlar
    if category == "uy-joy":
        base_checks.update({
            "joy": check_location_info(text),
            "xonalar": check_room_count(text),
            "maydoni": check_area_info(text),
            "tur": check_property_type(text)
        })
    
    elif category == "avtomobil":
        base_checks.update({
            "model": check_model_info(text, category),
            "yil": check_year_info(text),
            "probeg": check_mileage_info(text), 
            "holat": check_condition_info(text),
            "rang": check_color_info(text, category)
        })
    
    elif category == "telefon":
        base_checks.update({
            "model": check_model_info(text, category),
            "xotira": check_memory_info(text),
            "holat": check_condition_info(text),
            "rang": check_color_info(text, category)
        })
    
    elif category == "elektronika":
        base_checks.update({
            "model": check_model_info(text, category),
            "holat": check_condition_info(text),
            "kafolat": check_warranty_info(text)
        })
    
    elif category == "kiyim":
        base_checks.update({
            "o'lcham": check_size_info(text),
            "holat": check_condition_info(text),
            "rang": check_color_info(text, category),
            "material": check_material_info(text)
        })
    
    else:  # umumiy kategoriya
        base_checks.update({
            "holat": check_condition_info(text),
            "joy": check_location_info(text)
        })
    
    return base_checks

def check_price_info(text):
    """Narx ma'lumotini tekshirish - yaxshilangan"""
    price_patterns = [
        r'\d+\s*(?:so\'m|som|dollar|$|ruble|rubl)',
        r'narx[:\s]*\d+',
        r'\d+\s*ming',
        r'\d+\s*million',
        r'\d+\s*mln',
        r'\$\s*\d+',
        r'\d+\s*y\.e',  # yevro ekvivalenti
        r'\d+\s*baks',  # baks
        r'\d+\s*ye',    # yevro
        r'[0-9\s]+so\'m',
        r'[0-9\s]+som\b',
        r'\d{4,}',      # 4+ raqam = narx bo'lishi mumkin
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in price_patterns)
    
    return {
        "found": found,
        "question": "💰 Narxi qancha? (Aniq narxni yozing)",
        "suggestion": "Masalan: 2 500 000 so'm yoki $500"
    }

def check_contact_info(text):
    """Aloqa ma'lumotini tekshirish - yaxshilangan"""
    phone_patterns = [
        r'(\+?998)?\s*\d{2}\s*\d{3}\s*\d{2}\s*\d{2}',  # O'zbek formati
        r'\d{2}-\d{3}-\d{2}-\d{2}',                     # Tire bilan
        r'\d{9,}',                                       # 9+ raqam
        r'tel[:\s]*\d+',                                # tel: format
        r'telefon[:\s]*\d+',                            # telefon: format
        r'aloqa[:\s]*\d+',                               # aloqa: format
        r'\+\d{10,15}',                                  # xalqaro format
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in phone_patterns)
    
    return {
        "found": found,
        "question": "📞 Telefon raqamingiz qanday?",
        "suggestion": "Masalan: +998 99 123 45 67"
    }

def check_condition_info(text):
    """Holat ma'lumotini tekshirish - yaxshilangan"""
    condition_words = [
        "yangi", "ishlatilgan", "ideal", "yaxshi", "o'rtacha", 
        "a'lo", "zo'r", "defekt", "singan", "tuzatish", "ta'mir",
        "new", "used", "good", "excellent", "perfect", "bad",
        "original", "asl", "kafolat", "warranty", "garanti",
        "ishlaydi", "ishlamaydi", "buzilgan", "toza", "iflos",
        "eski", "eskirgan", "holatda", "holat", "sharoitda"
    ]
    
    found = any(word in text.lower() for word in condition_words)
    
    return {
        "found": found,
        "question": "📝 Mahsulot holati qanday?",
        "suggestion": "Masalan: yangi, ideal holatda, yoki kichik defekt bor"
    }

def check_location_info(text):
    """Joylashuv ma'lumotini tekshirish - yaxshilangan"""
    location_words = [
        # Viloyatlar
        "tashkent", "toshkent", "samarkand", "samarqand", "buxoro", "bukhoro",
        "farg'ona", "fargona", "namangan", "andijon", "andijan", 
        "qashqadaryo", "qarshi", "surxondaryo", "termiz", "xorazm", "urganch",
        "sirdaryo", "guliston", "jizzax", "jizax", "navoiy", "navoi",
        
        # Umumiy joylashuv belgilari
        "shahar", "tuman", "viloyat", "ko'cha", "manzil", "hudud", "joy",
        "da", "dan", "shahrida", "tumanida", "viloyatida",
        
        # Toshkent tumanlari
        "yunusobod", "mirzo", "olmazor", "shayxontohur", "sergeli", "chilonzor",
        "yakkasaroy", "mirobod", "bektemir", "uchtepa", "yashnobod",
        
        # Boshqa shaharlar
        "kokand", "qo'qon", "marg'ilon", "margilon", "nukus", "chirchiq"
    ]
    
    found = any(word in text.lower() for word in location_words)
    
    return {
        "found": found,
        "question": "📍 Qaysi shahar/hududda joylashgan?",
        "suggestion": "Masalan: Toshkent, Yunusobod tumani"
    }

def check_model_info(text, category):
    """Model/marka ma'lumotini tekshirish - yaxshilangan"""
    category_models = {
        "avtomobil": [
            # Mashina markalari
            "bmw", "mercedes", "toyota", "audi", "lexus", "hyundai", "kia",
            "nissan", "honda", "ford", "chevrolet", "volkswagen", "skoda",
            "peugeot", "renault", "opel", "mazda", "subaru", "mitsubishi",
            "daewoo", "lada", "vaz", "gaz", "uaz", "kamaz", "maz",
            # Modellar
            "corolla", "camry", "accord", "civic", "focus", "golf", "passat",
            "lacetti", "nexia", "matiz", "spark", "cobalt", "cruze", "aveo"
        ],
        "telefon": [
            # Telefon markalari
            "iphone", "samsung", "xiaomi", "huawei", "oppo", "vivo", "oneplus",
            "nokia", "sony", "lg", "motorola", "realme", "honor", "redmi",
            "galaxy", "note", "pro", "max", "plus", "mini", "air"
        ],
        "elektronika": [
            # Elektronika markalari
            "samsung", "lg", "sony", "apple", "dell", "hp", "lenovo", "asus",
            "acer", "msi", "canon", "nikon", "panasonic", "philips", "bosch",
            "macbook", "ipad", "laptop", "notebook", "kompyuter", "televizor",
            "monitor", "printer", "kamera", "playstation", "xbox"
        ]
    }
    
    if category not in category_models:
        # Umumiy marka/model so'zlari
        general_indicators = ["marka", "model", "tip", "turi", "nomi", "brand"]
        found = any(word in text.lower() for word in general_indicators)
        return {"found": found, "question": "🏷️ Marka/model nima?", "suggestion": "Aniq marka va model nomini yozing"}
    
    models = category_models[category]
    found = any(model in text.lower() for model in models)
    
    questions = {
        "avtomobil": "🚗 Mashina markasi va modeli nima?",
        "telefon": "📱 Telefon markasi va modeli qanday?",
        "elektronika": "💻 Qurilma markasi va modeli nima?"
    }
    
    return {
        "found": found,
        "question": questions.get(category, "🏷️ Marka/model nima?"),
        "suggestion": "Aniq marka va model nomini yozing"
    }

def check_color_info(text, category):
    """Rang ma'lumotini tekshirish"""
    colors = [
        "oq", "qora", "ko'k", "qizil", "sariq", "yashil", "pushti", 
        "kulrang", "jigarrang", "binafsha", "oltin", "kumush"
    ]
    
    color_relevant_categories = ["avtomobil", "telefon", "kiyim", "elektronika"]
    if category not in color_relevant_categories:
        return {"found": True, "question": "", "suggestion": ""}
    
    found = any(color in text.lower() for color in colors)
    
    return {
        "found": found,
        "question": "🎨 Rangi qanday?",
        "suggestion": "Masalan: oq, qora, ko'k va boshqalar"
    }

def check_description_quality(text):
    """Tavsif sifatini tekshirish"""
    word_count = len(text.split())
    
    # Juda qisqa tavsif
    if word_count < 5:
        return {
            "found": False,
            "question": "📝 Mahsulot haqida batafsil ma'lumot bering",
            "suggestion": "Kamida 5-10 so'zda tavsif qiling"
        }
    
    return {"found": True, "question": "", "suggestion": ""}

def get_category_requirements(category):
    """Har bir kategoriya uchun maxsus talablar"""
    requirements = {
        "avtomobil": ["yil", "probeg", "dvigatel"],
        "telefon": ["xotira", "akumulyator"],
        "uy-joy": ["xonalar", "maydoni", "qavat"],
        "elektronika": ["kafolat", "komplekt"],
        "kiyim": ["o'lcham", "material"]
    }
    
    return requirements.get(category, [])

def check_specific_requirement(text, requirement, category):
    """Maxsus talablarni tekshirish"""
    patterns = {
        "yil": [r'\d{4}\s*yil', r'20\d{2}', r'\d{4}'],
        "probeg": [r'\d+\s*km', r'probeg', r'\d+\s*ming km'],
        "dvigatel": [r'\d+\.?\d*\s*l', r'dvigatel', r'motor', r'benzin', r'dizel'],
        "xotira": [r'\d+\s*gb', r'xotira', r'memory'],
        "akumulyator": [r'batareya', r'akumulyator', r'\d+\s*mah'],
        "xonalar": [r'\d+\s*xona', r'xonali', r'room'],
        "maydoni": [r'\d+\s*m2', r'maydon', r'kvadrat'],
        "qavat": [r'\d+\s*qavat', r'qavat', r'etaj'],
        "kafolat": [r'kafolat', r'warranty', r'garanti'],
        "komplekt": [r'komplekt', r'to\'liq', r'quti'],
        "o'lcham": [r'o\'lcham', r'size', r'xl', r'l', r'm', r's'],
        "material": [r'material', r'mato', r'fabric']
    }
    
    questions = {
        "yil": "📅 Qaysi yil ishlab chiqarilgan?",
        "probeg": "🛣️ Probegi qancha? (km da)",
        "dvigatel": "⚙️ Dvigatel hajmi necha litr?",
        "xotira": "💾 Xotira hajmi qancha? (GB da)",
        "akumulyator": "🔋 Batareya holati qanday?",
        "xonalar": "🏠 Necha xonali?",
        "maydoni": "📏 Maydoni qancha? (m² da)",
        "qavat": "🏢 Necha qavatda?",
        "kafolat": "🛡️ Kafolat bormi?",
        "komplekt": "📦 Komplekt to'liqmi?",
        "o'lcham": "📐 O'lchami qanday? (S, M, L, XL)",
        "material": "🧵 Qanday materialdan?"
    }
    
    if requirement not in patterns:
        return {"found": True, "question": "", "suggestion": ""}
    
    found = any(re.search(pattern, text.lower()) for pattern in patterns[requirement])
    
    return {
        "found": found,
        "question": questions.get(requirement, f"❓ {requirement.title()} haqida ma'lumot bering"),
        "suggestion": f"{requirement.title()} ma'lumotini qo'shing"
    }

def calculate_completeness_score(checks):
    """To'liqlik ballini hisoblash - faqat zarur ma'lumotlar"""
    if not checks:
        return 0
    
    # Faqat eng zarur ma'lumotlar uchun vazn
    critical_requirements = {
        "narx": 40,      # Juda zarur
        "telefon": 40,   # Juda zarur
        "tavsif": 20     # Zarur
    }
    
    total_possible_score = 0
    earned_score = 0
    
    # Faqat mavjud va zarur bo'lgan tekshiruvlarni hisoblash
    for check_type, result in checks.items():
        if check_type in critical_requirements:
            weight = critical_requirements[check_type]
            total_possible_score += weight
            
            if result["found"]:
                earned_score += weight
    
    # Agar critical requirements mavjud bo'lmasa, barcha checksni hisoblash
    if total_possible_score == 0:
        total_possible_score = len(checks) * 10
        earned_score = sum(10 for result in checks.values() if result["found"])
    
    return int((earned_score / total_possible_score) * 100) if total_possible_score > 0 else 0

def assess_quality_rating(text, checks):
    """Sifat reytingini aniqlash"""
    score = calculate_completeness_score(checks)
    word_count = len(text.split())
    
    # So'z soni bo'yicha qo'shimcha ball
    if word_count >= 10:
        score += 10
    elif word_count >= 7:
        score += 5
    
    # Batafsil tavsif uchun bonus
    if any(word in text.lower() for word in ["holat", "narx", "rang", "model"]):
        score += 5
    
    score = min(100, score)
    
    if score >= 90:
        return "A'lo"
    elif score >= 75:
        return "Yaxshi" 
    elif score >= 60:
        return "O'rtacha"
    elif score >= 40:
        return "Past"
    else:
        return "Juda past"

def generate_followup_questions(missing_info):
    """Qo'shimcha savollar yaratish"""
    if not missing_info:
        return []
    
    # Eng muhim savollarni birinchi o'ringa qo'yish
    priority_order = ["narx", "telefon", "holat", "model", "joy"]
    
    sorted_missing = sorted(missing_info, 
                          key=lambda x: priority_order.index(x["type"]) 
                          if x["type"] in priority_order else 999)
    
    # Maksimal 3 ta savol
    return sorted_missing[:3]

# Duplicate olib tashlandi - faqat 292-qatordagi asosiy funksiya qoldi

# Uy-joy uchun maxsus funksiyalar
def check_room_count(text):
    """Xonalar sonini tekshirish"""
    room_patterns = [
        r'\d+\s*xona', r'\d+\s*xonali', r'xona\s*\d+',
        r'\d+\s*room', r'room\s*\d+'
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in room_patterns)
    
    return {
        "found": found,
        "question": "🏠 Necha xonali?",
        "suggestion": "Masalan: 3 xonali, 2 xona"
    }

def check_area_info(text):
    """Maydon ma'lumotini tekshirish"""
    area_patterns = [
        r'\d+\s*m2', r'\d+\s*kvadrat', r'maydon\s*\d+',
        r'\d+\s*kv', r'\d+\s*sotix'
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in area_patterns)
    
    return {
        "found": found,
        "question": "📏 Maydoni qancha? (m² da)",
        "suggestion": "Masalan: 120 m², 3 sotix"
    }

def check_property_type(text):
    """Mulk turini tekshirish"""
    property_types = [
        "kvartira", "uy", "villa", "dacha", "ofis", "magazin", "yer",
        "xonadon", "bino", "bog", "hover"
    ]
    
    found = any(ptype in text.lower() for ptype in property_types)
    
    return {
        "found": found,
        "question": "🏘️ Qanday turdagi mulk?",
        "suggestion": "Masalan: kvartira, uy, ofis"
    }

# Avtomobil uchun maxsus funksiyalar
def check_year_info(text):
    """Yil ma'lumotini tekshirish"""
    year_patterns = [
        r'20\d{2}', r'\d{4}\s*yil', r'yil\s*20\d{2}'
    ]
    
    found = any(re.search(pattern, text) for pattern in year_patterns)
    
    return {
        "found": found,
        "question": "📅 Qaysi yil ishlab chiqarilgan?",
        "suggestion": "Masalan: 2018 yil, 2020"
    }

def check_mileage_info(text):
    """Probeg ma'lumotini tekshirish"""
    mileage_patterns = [
        r'\d+\s*km', r'probeg\s*\d+', r'\d+\s*ming\s*km'
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in mileage_patterns)
    
    return {
        "found": found,
        "question": "🛣️ Probegi qancha? (km da)",
        "suggestion": "Masalan: 120000 km, 50 ming km"
    }

# Telefon uchun maxsus funksiyalar
def check_memory_info(text):
    """Xotira ma'lumotini tekshirish"""
    memory_patterns = [
        r'\d+\s*gb', r'xotira\s*\d+', r'\d+\s*giga'
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in memory_patterns)
    
    return {
        "found": found,
        "question": "💾 Xotira hajmi qancha?",
        "suggestion": "Masalan: 128GB, 64 GB"
    }

# Elektronika uchun maxsus funksiyalar  
def check_warranty_info(text):
    """Kafolat ma'lumotini tekshirish"""
    warranty_words = [
        "kafolat", "warranty", "garanti", "bor", "mavjud"
    ]
    
    found = any(word in text.lower() for word in warranty_words)
    
    return {
        "found": found,
        "question": "🛡️ Kafolat bormi?",
        "suggestion": "Masalan: kafolat bor, 1 yil kafolat"
    }

# Kiyim uchun maxsus funksiyalar
def check_size_info(text):
    """O'lcham ma'lumotini tekshirish"""
    size_patterns = [
        r'\b[smlx]+\b', r'o\'lcham', r'size', r'\d{2,3}\s*sm'
    ]
    
    found = any(re.search(pattern, text.lower()) for pattern in size_patterns)
    
    return {
        "found": found,
        "question": "📐 O'lchami qanday?",
        "suggestion": "Masalan: L, XL, 42 o'lcham"
    }

def check_material_info(text):
    """Material ma'lumotini tekshirish"""
    materials = [
        "paxta", "jun", "teri", "plastik", "metall", "yog'och",
        "material", "mato", "fabric"
    ]
    
    found = any(material in text.lower() for material in materials)
    
    return {
        "found": found,
        "question": "🧵 Qanday materialdan?",
        "suggestion": "Masalan: paxta, jun, teri"
    }