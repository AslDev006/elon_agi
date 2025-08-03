#!/usr/bin/env python3
"""
Structure funksiyasini test qilish
"""

from agi_core.tahrir import structure_ad_content

# Test matn
test_text = "iPhone 13 sotiladi. 128GB xotirali. Yangi holatda. 900 dollar. Telefon 998901234567"

print("🧪 STRUCTURE TEST")
print("=" * 40)
print(f"Kiritilgan matn: {test_text}")
print("=" * 40)
print("Strukturali format:")
print(structure_ad_content(test_text, "telefon"))