#!/usr/bin/env python3
"""
Local Run - Har qanday joyda ishga tushirish
"""

import os
import sys
import subprocess
import time

def check_dependencies():
    """Dependencies tekshirish"""
    print("🔍 Dependencies tekshirilmoqda...")
    
    try:
        import telebot
        print("✅ pytelegrambotapi mavjud")
    except ImportError:
        print("❌ pytelegrambotapi o'rnatilmagan")
        print("🔧 O'rnatish: pip install pytelegrambotapi")
        return False
    
    try:
        import requests
        print("✅ requests mavjud")
    except ImportError:
        print("❌ requests o'rnatilmagan")
        print("🔧 O'rnatish: pip install requests")
        return False
    
    return True

def setup_environment():
    """Environment sozlash"""
    if not os.getenv('BOT_TOKEN'):
        print("⚙️ Environment variables sozlanmagan")
        
        # .env faylini tekshirish
        if os.path.exists('.env'):
            print("✅ .env fayli topildi")
            try:
                from dotenv import load_dotenv
                load_dotenv()
                print("✅ .env fayli yuklandi")
            except ImportError:
                print("⚠️ python-dotenv o'rnatilmagan, manual setup")
        else:
            print("ℹ️ .env fayli yaratish:")
            print("BOT_TOKEN=sizning_bot_tokeningiz")
            print("CHANNEL_ID=sizning_kanal_id")

def run_with_keepalive():
    """Keep alive bilan ishga tushirish"""
    print("🚀 Bot keep-alive bilan ishga tushmoqda...")
    
    try:
        # Keep alive script mavjudligini tekshirish
        if os.path.exists('keep_alive.py'):
            subprocess.run([sys.executable, 'keep_alive.py'])
        else:
            print("❌ keep_alive.py topilmadi")
            print("🔄 Oddiy rejimda ishga tushirish...")
            subprocess.run([sys.executable, 'production_bot.py'])
    except KeyboardInterrupt:
        print("🛑 Bot to'xtatildi")
    except Exception as e:
        print(f"❌ Xato: {e}")

def main():
    """Asosiy funksiya"""
    print("🤖 E'lon AGI Bot - Local Deployment")
    print("=" * 40)
    
    # Dependencies tekshirish
    if not check_dependencies():
        print("❌ Dependencies o'rnatib qayta ishga tushiring")
        return
    
    # Environment sozlash
    setup_environment()
    
    # Bot ishga tushirish
    run_with_keepalive()

if __name__ == "__main__":
    main()