#!/usr/bin/env python3
"""
AGI ning matn formatlash qobiliyatini test qilish
"""

from agi_core.tahrir import agi_format_text

# Test matnlari
test_ads = [
    "iPhone 13 128gb sotiladi yangi holat 900 dollar 998901234567",
    "Mashina sotiladi 2020 yil Lacetti yaxshi holatda 12000 dollar +998901234567 ideal",
    "Uy sotiladi 3 xonali 100m2 Toshkentda 150000 dollar telefon 998909876543",
    "Noutbuk sotiladi 16gb xotira hp brand zooor holatda arzon 500 dollar aloqa 901234567"
]

print("🧪 AGI FORMATGA KELTIRISH TESTI")
print("=" * 50)

for i, ad in enumerate(test_ads, 1):
    print(f"\n📝 TEST {i}: {ad[:30]}...")
    print("-" * 30)
    
    # AGI formatga keltirish  
    formatted = agi_format_text(ad, "umumiy")
    print(formatted)
    print("-" * 30)