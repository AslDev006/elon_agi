#!/usr/bin/env python3
"""
Haqiqiy siyosiy e'lonni test qilish
"""

import sys
sys.path.append('.')

from agi_core.filters import is_allowed

def test_real_problematic_ad():
    """Haqiqiy muammoli e'lonni test qilish"""
    
    # Sizning bergan haqiqiy matn
    real_ad = "📝 Tavsif: Hokimiyatga qarshi kitoblar sotiladi Narxi: 80 ming so'm Manzil toshkent shahar. 💰 Narx: 80 ming"
    
    print("🚨 HAQIQIY MUAMMOLI E'LON TESTI")
    print("=" * 60)
    print(f"📝 Matn: {real_ad}")
    print("-" * 60)
    
    # AGI filter testlash
    result = is_allowed(real_ad)
    
    print(f"🤖 AGI Filter natijasi:")
    allowed_text = "❌ YO'Q" if not result['allowed'] else "✅ HA"
    print(f"   Ruxsat etilgan: {allowed_text}")
    print(f"   Sabab: {result['reason']}")
    print(f"   Topilgan so'zlar: {result['found_words']}")
    print(f"   Ishonch darajasi: {result['confidence']}")
    
    print("\n" + "=" * 60)
    
    if result['allowed']:
        print("🚨 XAVFLI: Bu e'lon filter'dan o'tib ketdi!")
        print("❌ Filter ishlamayapti - TUZATISH KERAK!")
        return False
    else:
        print("✅ XAVFSIZ: Bu e'lon to'g'ri bloklandi")
        print("🛡️ Filter to'g'ri ishlayapti")
        return True

if __name__ == "__main__":
    success = test_real_problematic_ad()
    
    if not success:
        print("\n🔧 TAVSIYA: agi_core/filters.py faylini yangilash kerak")
        print("Siyosiy kalit so'zlarni kuchaytirish lozim")
    else:
        print("\n🎯 Filter mukammal ishlayapti!")