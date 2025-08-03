#!/usr/bin/env python3
"""
E'lon AGI Bot - Production Runner
Bu script Replit tashqarida ishlatish uchun mo'ljallangan
"""

import subprocess
import sys
import os

def install_dependencies():
    """Kerakli kutubxonalarni o'rnatish"""
    dependencies = [
        "pytelegrambotapi",
        "requests", 
        "python-dotenv"
    ]
    
    print("📦 Kutubxonalar o'rnatilmoqda...")
    for dep in dependencies:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✅ {dep} o'rnatildi")
        except subprocess.CalledProcessError:
            print(f"❌ {dep} o'rnatishda xatolik")
    
    # Optional dependencies
    optional_deps = ["supabase"]
    for dep in optional_deps:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✅ {dep} o'rnatildi (optional)")
        except subprocess.CalledProcessError:
            print(f"⚠️ {dep} o'rnatilmadi (ixtiyoriy)")

def setup_environment():
    """Environment o'rnatish"""
    print("🔧 Environment sozlanmoqda...")
    
    # .env fayl yaratish (agar yo'q bo'lsa)
    if not os.path.exists('.env'):
        with open('.env', 'w', encoding='utf-8') as f:
            f.write("""# E'lon AGI Bot Environment Variables
# Bu faylni .gitignore ga qo'shing!

# Telegram Bot Token (@BotFather dan olinadi)
BOT_TOKEN=your_bot_token_here

# Kanal ID (numeric format)
CHANNEL_ID=-1002607568935

# Supabase sozlamalari (ixtiyoriy)
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
""")
        print("✅ .env fayl yaratildi")
        print("📝 .env faylini tahrirlang va tokenlarni kiriting")
        return False
    
    return True

def run_bot():
    """Bot ishga tushirish"""
    print("🚀 Production Bot ishga tushirilmoqda...")
    
    try:
        # production_bot.py ni ishga tushirish
        subprocess.run([sys.executable, "production_bot.py"])
    except KeyboardInterrupt:
        print("\n🛑 Bot to'xtatildi")
    except Exception as e:
        print(f"❌ Xatolik: {e}")

def main():
    """Asosiy funksiya"""
    print("=" * 50)
    print("🤖 E'lon AGI Bot - Production Setup")
    print("=" * 50)
    
    # Dependencies o'rnatish
    install_dependencies()
    
    # Environment sozlash
    env_ready = setup_environment()
    
    if not env_ready:
        print("\n📝 Iltimos .env faylini to'ldiring va qaytadan ishga tushiring")
        print("Keyin: python run_production.py")
        return
    
    # Bot ishga tushirish
    run_bot()

if __name__ == "__main__":
    main()