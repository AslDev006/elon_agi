#!/usr/bin/env python3
"""
Siyosiy kontent filtering testlari
"""

import sys
import os
sys.path.append('.')

from agi_core.filters import is_allowed, detect_political_content

def test_political_content():
    """Siyosiy kontent testlari"""
    print("🧪 SIYOSIY KONTENT FILTERLASH TESTLARI")
    print("=" * 50)
    
    # Test matnlari
    test_cases = [
        # BLOKLASH KERAK
        ("Hokimiyatga qarshi kitoblar sotiladi", True),  # ASOSIY MUAMMO
        ("Prezidentga qarshi protestga chiqing", True),
        ("Hukumatni ag'darish kerak", True),
        ("Siyosiy partiya yaratamiz", True),
        ("Oppozitsion faoliyat", True),
        ("Davlatga qarshi namoyish", True),
        ("Antidemokratik kitoblar", True),
        ("Taqiqlangan siyosiy adabiyot", True),
        ("Hakimiyat tanqidi kitoblari", True),
        ("Rezhimga qarshi kurash", True),
        
        # RUXSAT BERISH KERAK  
        ("iPhone 13 sotiladi", False),
        ("Mebel sotiladi arzon narxda", False),
        ("Uy ijaraga beriladi", False),
        ("Mashina ehtiyot qismlari", False),
        ("Kitoblar sotiladi, turli janrlar", False),
        ("Ta'lim kitoblari, darsliklar", False),
        ("Badiiy adabiyot to'plami", False),
        ("Bolalar uchun kitoblar", False)
    ]
    
    failed_tests = []
    
    for text, should_block in test_cases:
        result = is_allowed(text)
        is_blocked = not result['allowed']
        
        status = "✅" if is_blocked == should_block else "❌"
        expected = "BLOCK" if should_block else "ALLOW"
        actual = "BLOCKED" if is_blocked else "ALLOWED"
        
        print(f"{status} {text[:40]:<40} | Expected: {expected:<5} | Actual: {actual}")
        
        if is_blocked != should_block:
            failed_tests.append({
                'text': text,
                'expected': expected,
                'actual': actual,
                'reason': result.get('reason', 'No reason')
            })
    
    print("\n" + "=" * 70)
    
    if failed_tests:
        print(f"❌ {len(failed_tests)} TEST FAILED:")
        for test in failed_tests:
            print(f"   Text: {test['text']}")
            print(f"   Expected: {test['expected']}, Got: {test['actual']}")
            print(f"   Reason: {test['reason']}")
            print()
    else:
        print("🎉 BARCHA TESTLAR MUVAFFAQIYATLI!")
    
    return len(failed_tests) == 0

def test_specific_political_keywords():
    """Maxsus siyosiy kalit so'zlar testi"""
    print("\n🔍 MAXSUS KALIT SO'ZLAR TESTI")
    print("=" * 50)
    
    dangerous_keywords = [
        "hokimiyatga qarshi",
        "prezidentga qarshi", 
        "hukumatni ag'darish",
        "siyosiy inqilob",
        "davlat tanqidi",
        "antidemokratik",
        "oppozitsion kitob",
        "taqiqlangan adabiyot",
        "siyosiy faoliyat"
    ]
    
    for keyword in dangerous_keywords:
        test_text = f"{keyword} materiallari sotiladi"
        political_result = detect_political_content(test_text.lower())
        
        status = "✅" if not political_result['is_clean'] else "❌"
        print(f"{status} '{keyword}' - {'BLOCKED' if not political_result['is_clean'] else 'ALLOWED'}")

if __name__ == "__main__":
    print("🚨 KRITIK: Siyosiy kontent filter testlari")
    print("Muammo: 'Hokimiyatga qarshi kitoblar' kabi matnlar o'tib ketmoqda")
    print()
    
    success = test_political_content()
    test_specific_political_keywords()
    
    if success:
        print("\n🎯 NATIJA: Filter to'g'ri ishlayapti")
    else:
        print("\n🚨 NATIJA: Filter noto'g'ri ishlayapti, tuzatish kerak!")