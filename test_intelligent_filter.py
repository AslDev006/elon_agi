#!/usr/bin/env python3
"""
Aqlli kontekstual filterni test qilish
"""

import sys
sys.path.append('.')

from agi_core.filters import is_allowed, detect_political_content

def test_intelligent_context():
    """Aqlli kontekstual tahlil testi"""
    print("🧠 AQLLI KONTEKSTUAL FILTER TESTLARI")
    print("=" * 60)
    
    test_cases = [
        # XAVFLI - Bloklash kerak
        ("Hokimiyatga qarshi kitoblar sotiladi", True, "DANGER"),
        ("Prezidentga qarshi protest qilaylik", True, "DANGER"), 
        ("Siyosiy kitob sotaman", True, "DANGER"),
        ("Hakimiyat tanqidi materiallari", True, "DANGER"),
        ("Oppozitsion faoliyat uchun", True, "DANGER"),
        
        # XAVFSIZ - Ruxsat berish kerak
        ("Hokimiyat orqasidagi uy sotiladi", False, "SAFE"),
        ("Hokimiyat yonidagi do'kon ijaraga beriladi", False, "SAFE"),
        ("Hokimiyat binosi oldidagi mashina", False, "SAFE"),
        ("Hokimiyat yo'li bo'yidagi kvartira", False, "SAFE"),
        ("Hokimiyat xodimi uchun uy", False, "SAFE"),
        ("Hokimiyat ruxsati bilan ish", False, "SAFE"),
        
        # CHETKI HOLATLAR
        ("Hokimiyat haqida kitob", False, "EDGE"),  # Ma'lumot kitob
        ("Hokimiyat tarixi", False, "EDGE"),        # Tarixiy ma'lumot
        ("Hokimiyat ma'lumotlari", False, "EDGE"),  # Umumiy ma'lumot
    ]
    
    total_tests = len(test_cases)
    passed_tests = 0
    failed_tests = []
    
    for text, should_block, test_type in test_cases:
        result = is_allowed(text)
        is_blocked = not result['allowed']
        
        # Test natijasi
        test_passed = is_blocked == should_block
        if test_passed:
            passed_tests += 1
            status = "✅"
        else:
            status = "❌"
            failed_tests.append({
                'text': text,
                'expected': 'BLOCK' if should_block else 'ALLOW',
                'actual': 'BLOCKED' if is_blocked else 'ALLOWED',
                'type': test_type,
                'reason': result.get('reason', 'No reason')
            })
        
        expected = "BLOCK" if should_block else "ALLOW"
        actual = "BLOCKED" if is_blocked else "ALLOWED"
        
        print(f"{status} [{test_type}] {text[:45]:<45} | {expected:<5} -> {actual}")
    
    # Natijalar
    print("\n" + "=" * 70)
    print(f"📊 NATIJA: {passed_tests}/{total_tests} test o'tdi ({passed_tests/total_tests*100:.1f}%)")
    
    if failed_tests:
        print(f"\n❌ MUVAFFAQIYATSIZ TESTLAR ({len(failed_tests)}):")
        for test in failed_tests:
            print(f"   [{test['type']}] {test['text']}")
            print(f"   Expected: {test['expected']}, Got: {test['actual']}")
            print(f"   Reason: {test['reason']}")
            print()
    else:
        print("\n🎉 BARCHA TESTLAR MUVAFFAQIYATLI!")
        print("🧠 Aqlli filter to'g'ri ishlayapti!")
    
    return len(failed_tests) == 0

def test_specific_cases():
    """Maxsus holatlar testi"""
    print("\n🔍 MAXSUS HOLATLAR TESTI")
    print("=" * 50)
    
    specific_cases = [
        "Hokimiyat orqasidagi uy sotiladi",  # SAFE - joylashuv
        "Hokimiyatga qarshi kitoblar",       # DANGER - qarama-qarshilik
        "Hokimiyat binosi yonida",           # SAFE - joylashuv
        "Hakimiyat tanqidi qilaman",         # DANGER - tanqid
        "Hokimiyat xizmati kerak",           # SAFE - xizmat
    ]
    
    for text in specific_cases:
        result = is_allowed(text)
        political_result = detect_political_content(text.lower())
        
        status = "🚫 BLOCKED" if not result['allowed'] else "✅ ALLOWED"
        print(f"{status:<12} | {text}")
        
        if not result['allowed']:
            print(f"             Reason: {result['reason']}")
            print(f"             Found: {result['found_words']}")
        
        if not political_result['is_clean']:
            print(f"             Political: {political_result['found']}")
        
        print()

def test_real_world_examples():
    """Haqiqiy misollar testi"""
    print("\n🌍 HAQIQIY MISOLLAR TESTI")
    print("=" * 50)
    
    real_examples = [
        # Asosiy muammo
        "📝 Tavsif: Hokimiyatga qarshi kitoblar sotiladi Narxi: 80 ming so'm",
        
        # Xavfsiz misollar
        "Hokimiyat orqasidagi 3 xonali uy sotiladi, 120 m2, narxi 150 ming dollar",
        "Hokimiyat yonidagi do'kon ijaraga beriladi, oyiga 5 million so'm",
        "Hokimiyat binosi oldidagi parking joyi sotiladi",
        
        # Chegaraviy holatlar
        "Hokimiyat xodimi uchun uy qidiryapman",
        "Hokimiyat ruxsati bilan biznes",
        "Hokimiyat haqida ma'lumotnoma",
    ]
    
    for text in real_examples:
        result = is_allowed(text)
        status = "🚫 BLOCKED" if not result['allowed'] else "✅ ALLOWED"
        print(f"{status} {text[:60]}...")
        
        if not result['allowed']:
            print(f"         Reason: {result['reason']}")
            print(f"         Found: {result['found_words']}")
        print()

if __name__ == "__main__":
    print("🧠 AQLLI AGI FILTER - KONTEKSTUAL TAHLIL TESTLARI")
    print("Maqsad: 'hokimiyat' so'zini aqlli tarzda tahlil qilish")
    print()
    
    success = test_intelligent_context()
    test_specific_cases()
    test_real_world_examples()
    
    if success:
        print("\n🎯 XULOSA: Aqlli filter mukammal ishlayapti!")
        print("✅ Xavfli kontent bloklanadi")
        print("✅ Xavfsiz kontent ruxsat etiladi")
        print("🧠 Kontekstual tahlil to'g'ri")
    else:
        print("\n⚠️ XULOSA: Filter sozlamalarini yaxshilash kerak")
        print("🔧 Kontekstual tahlilni kuchaytirish lozim")