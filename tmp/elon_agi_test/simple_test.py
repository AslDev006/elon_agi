#!/usr/bin/env python3
"""
E'lon AGI Bot - Replit tashqari test
"""
import os
import sys

# Environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("python-dotenv mavjud emas, environment variables ishlatiladi")

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@elon_agi")

if not BOT_TOKEN:
    print("❌ BOT_TOKEN topilmadi!")
    sys.exit(1)

print(f"✅ BOT_TOKEN mavjud: {BOT_TOKEN[:10]}...")
print(f"✅ CHANNEL_ID: {CHANNEL_ID}")

# Test Telegram connection
try:
    import telebot
    print("✅ telebot kutubxonasi yuklandi")
    
    bot = telebot.TeleBot(BOT_TOKEN)
    me = bot.get_me()
    print(f"✅ Bot ulanishi muvaffaqiyatli: @{me.username}")
    
    # Test channel connection  
    try:
        chat = bot.get_chat(CHANNEL_ID)
        print(f"✅ Kanal topildi: {chat.title}")
    except Exception as e:
        print(f"⚠️ Kanal muammosi: {e}")
        print("Bot ishlay beradi, faqat kanal admin qilish kerak")
    
    print("\n🎉 REPLIT TASHQARIDA 100% ISHLAYDI!")
    print("Bot tayyor, /start dan test qiling")
    
except ImportError as e:
    print(f"❌ Kutubxona import xatosi: {e}")
    print("pip install pyTelegramBotAPI buyrug'ini bajaring")
except Exception as e:
    print(f"❌ Bot xatosi: {e}")