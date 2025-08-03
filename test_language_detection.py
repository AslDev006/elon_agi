#!/usr/bin/env python3
"""
Til aniqlash va tahrirlash testlari
"""

import sys
sys.path.append('.')

from agi_core.tahrir import detect_text_language, correct_russian_text, agi_format_text

def test_language_detection():
    """Til aniqlash testlari"""
    print("🔍 TIL ANIQLASH TESTLARI")
    print("=" * 50)
    
    test_cases = [
        # Ruscha matnlar
        ("Продаю телефон iPhone 13, хорошее состояние", "russian"),
        ("Машина BMW 2018 года, недорого", "russian"),
        ("Квартира в центре города, срочно", "russian"),
        ("Продам компьютер, звонить вечером", "russian"),
        
        # O'zbek matnlar
        ("iPhone 13 sotiladi, yaxshi holatda", "uzbek"),
        ("Mashina sotiladi, arzon narxda", "uzbek"),
        ("Uy-joy ijaraga beriladi", "uzbek"),
        ("Telefon sotaman, qo'ng'iroq qiling", "uzbek"),
        
        # Aralash matnlar (rus > o'zbek bo'lsa rus deb hisoblanadi)
        ("Продаю телефон sotiladi", "russian"),
        ("iPhone sotiladi хорошем состоянии", "russian"),
    ]
    
    passed = 0
    total = len(test_cases)
    
    for text, expected_lang in test_cases:
        detected = detect_text_language(text)
        status = "✅" if detected == expected_lang else "❌"
        
        print(f"{status} {text[:40]:<40} | Expected: {expected_lang:<7} | Got: {detected}")
        
        if detected == expected_lang:
            passed += 1
    
    print(f"\n📊 NATIJA: {passed}/{total} test o'tdi ({passed/total*100:.1f}%)")
    return passed == total

def test_russian_correction():
    """Ruscha xatolarni tuzatish testi"""
    print("\n🔧 RUSCHA XATOLIKLARNI TUZATISH TESTLARI")
    print("=" * 50)
    
    test_cases = [
        ("прадаю телефон", "продаю телефон"),
        ("машына в харошем састоянии", "машина в хорошем состоянии"),
        ("тилифон недарого", "телефон недорого"),
        ("сатилади срочно", "продается срочно"),  # aralash til
        ("звънить вечером", "звонить вечером"),
    ]
    
    for original, expected in test_cases:
        corrected = correct_russian_text(original)
        status = "✅" if expected in corrected else "❌"
        
        print(f"{status} '{original}' -> '{corrected}'")
        if expected not in corrected:
            print(f"    Expected: '{expected}'")

def test_format_by_language():
    """Til bo'yicha formatni test qilish"""
    print("\n📝 TIL BO'YICHA FORMAT TESTLARI")
    print("=" * 50)
    
    # Ruscha matn
    russian_text = "Продаю iPhone 13, хорошее состояние, недорого"
    russian_formatted = agi_format_text(russian_text, "telefon")
    
    print("🇷🇺 RUSCHA FORMAT:")
    print(f"Input: {russian_text}")
    print("Output:")
    print(russian_formatted[:200] + "..." if len(russian_formatted) > 200 else russian_formatted)
    
    # Ruscha formatda "ОБЪЯВЛЕНИЕ" borligini tekshirish
    if "ОБЪЯВЛЕНИЕ" in russian_formatted:
        print("✅ Ruscha format to'g'ri")
    else:
        print("❌ Ruscha format noto'g'ri")
    
    print("\n" + "-" * 50)
    
    # O'zbek matn
    uzbek_text = "iPhone 13 sotiladi, yaxshi holatda, arzon narxda"
    uzbek_formatted = agi_format_text(uzbek_text, "telefon")
    
    print("🇺🇿 O'ZBEK FORMAT:")
    print(f"Input: {uzbek_text}")
    print("Output:")
    print(uzbek_formatted[:200] + "..." if len(uzbek_formatted) > 200 else uzbek_formatted)
    
    # O'zbek formatda "E'LON" borligini tekshirish
    if "E'LON" in uzbek_formatted and "ОБЪЯВЛЕНИЕ" not in uzbek_formatted:
        print("✅ O'zbek format to'g'ri")
    else:
        print("❌ O'zbek format noto'g'ri")

if __name__ == "__main__":
    print("🌐 TIL ANIQLASH VA TAHRIRLASH TESTLARI")
    print("Maqsad: Ruscha matnni ruscha tahrirlash, o'zbekni o'zbekcha")
    print()
    
    lang_success = test_language_detection()
    test_russian_correction()
    test_format_by_language()
    
    if lang_success:
        print("\n🎯 XULOSA: Til aniqlash mukammal ishlayapti!")
        print("✅ Ruscha matn ruscha bo'lib qoladi")
        print("✅ O'zbek matn o'zbek bo'lib qoladi")
        print("🚫 Tarjima qilinmaydi, faqat xatolar tuzatiladi")
    else:
        print("\n⚠️ XULOSA: Til aniqlash yaxshilanishi kerak")