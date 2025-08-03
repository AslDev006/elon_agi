#!/usr/bin/env python3
"""
E'lon AGI Bot - Yakuniy versiya (Kanal muammosiz)
"""
import telebot
from telebot import types
import logging
import os  
import re
import time
from datetime import datetime

def get_bot_token():
    """Bot tokenni olish"""
    token = os.getenv("BOT_TOKEN")
    if token:
        return token
    
    print("🤖 E'lon AGI Bot")
    print("=" * 30)
    print("Bot Token kerak!")
    print("1. @BotFather ga boring")
    print("2. /newbot buyrug'i bilan yangi bot yarating")  
    print("3. Token ni shu yerga kiriting")
    print()
    
    token = input("Bot Token: ").strip()
    if not token:
        print("❌ Token kiritilmadi!")
        exit(1)
    
    return token

# Bot setup
BOT_TOKEN = get_bot_token()
# Kanal ID aniqlash - har xil formatlarni qo'llab-quvvatlash
def get_channel_id():
    """Kanal ID ni to'g'ri formatda olish"""
    channel = os.getenv("CHANNEL_ID", "@elon_agi")
    
    # URL formatdan @ formatga o'tkazish
    if channel.startswith("https://t.me/"):
        channel = "@" + channel.split("/")[-1]
    elif not channel.startswith("@") and not channel.startswith("-"):
        channel = "@" + channel
    
    return channel

CHANNEL_ID = get_channel_id()

print(f"✅ Bot Token: {BOT_TOKEN[:10]}...")
print(f"✅ Kanal: {CHANNEL_ID}")

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Bot yaratish
bot = telebot.TeleBot(BOT_TOKEN, parse_mode='HTML')

# Kategoriya emojilari
CATEGORY_EMOJIS = {
    "avtomobil": "🚗", "telefon": "📱", "uy-joy": "🏠", "kiyim": "👕",
    "elektronika": "💻", "mebel": "🪑", "sport": "⚽", "kitob": "📚", 
    "ish": "💼", "xizmat": "🔧", "umumiy": "📦"
}

def detect_category(text):
    """Kategoriya aniqlash"""
    text_lower = text.lower()
    
    keywords = {
        "avtomobil": ["mashina", "avtomobil", "nexia", "lacetti", "bmw", "mercedes"],
        "telefon": ["telefon", "iphone", "samsung", "xiaomi", "redmi"],
        "uy-joy": ["uy", "xonadon", "kvartira", "hovli", "ijara"],
        "kiyim": ["kiyim", "ko'ylak", "shim", "futbolka", "tufli"],
        "elektronika": ["kompyuter", "laptop", "televizor", "muzlatgich"],
        "mebel": ["mebel", "divan", "krovat", "stol", "shkaf"],
        "kitob": ["kitob", "darslik", "roman"],
        "ish": ["ish", "vakansiya", "xodim", "ishchi"],
        "xizmat": ["xizmat", "ta'mirlash", "qurilish", "dizayn"]
    }
    
    for category, words in keywords.items():
        for word in words:
            if word in text_lower:
                return category
    
    return "umumiy"

def extract_phone(text):
    """Telefon raqam aniqlash"""
    patterns = [r'\+998\d{9}', r'998\d{9}', r'\d{9}']
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group()
    return None

def extract_price(text):
    """Narx aniqlash"""
    patterns = [r'\d+[\s,]*\$', r'\d+[\s,]*dollar', r'\d+[\s,]*so\'m', r'\d+[\s,]*ming']
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group()
    return None

def format_ad(text, category):
    """E'lonni formatlash"""
    emoji = CATEGORY_EMOJIS.get(category, "📦")
    phone = extract_phone(text)
    price = extract_price(text)
    
    formatted = f"""{emoji} <b>E'LON AGI</b>
━━━━━━━━━━━━━━━━━━━━

📝 <b>Tavsif:</b> 
{text}"""
    
    if price:
        formatted += f"\n\n💰 <b>Narx:</b> {price}"
    if phone:
        formatted += f"\n📞 <b>Aloqa:</b> {phone}"
    
    formatted += f"""

━━━━━━━━━━━━━━━━━━━━
📅 <b>Sana:</b> {datetime.now().strftime('%d.%m.%Y')}
🏷️ #{category} #elonagi

💬 <b>Bot orqali:</b> @ElonAGI_bot"""
    
    return formatted

def is_complete_ad(text):
    """E'lon to'liqligini tekshirish"""
    has_phone = extract_phone(text) is not None
    has_price = extract_price(text) is not None
    has_content = len(text.strip()) > 10
    
    return has_phone and has_price and has_content

@bot.message_handler(commands=['start'])
def start_command(message):
    """Start buyruq"""
    try:
        user_name = message.from_user.first_name or "Foydalanuvchi"
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        btn_create = types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad")
        btn_help = types.InlineKeyboardButton("❓ Yordam", callback_data="help")
        btn_channel = types.InlineKeyboardButton("📺 Kanal", url="https://t.me/elon_agi")
        
        markup.add(btn_create, btn_help)
        markup.add(btn_channel)
        
        welcome_text = f"""🤖 <b>Assalomu alaykum, {user_name}!</b>

🧠 <b>E'lon AGI Bot</b>ga xush kelibsiz!

Bu bot sizning e'lonlaringizni:
✅ Professional formatda tahrirlaydi
✅ To'g'ri kategoriyaga ajratadi  
✅ @elon_agi kanaliga chiqaradi

👇 Tugmalardan birini tanlang:"""
        
        bot.send_message(message.chat.id, welcome_text, reply_markup=markup)
        logger.info(f"Start command sent to {user_name}")
        
    except Exception as e:
        logger.error(f"Start command error: {e}")
        bot.send_message(message.chat.id, "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring.")

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    """Tugma bosilganda"""
    try:
        if call.data == "create_ad":
            bot.edit_message_text(
                "📝 <b>E'lon Yaratish</b>\n\nE'lon yozish qoidalari:\n• Mahsulot nomini yozing\n• Narxni ko'rsating\n• Telefon raqam qo'shing (+998)\n• Tavsifni batafsil yozing\n\n✍️ E'lon matnini yuboring:",
                call.message.chat.id, call.message.message_id
            )
        elif call.data == "help":
            help_text = "❓ <b>Yordam</b>\n\nBot qanday ishlaydi:\n1. E'lon matnini yuboring\n2. Bot tekshiradi va tahrirlaydi\n3. Kanalga professional formatda chiqaradi\n\n📋 Kategoriyalar:\n🚗 Avtomobil\n📱 Telefon\n🏠 Uy-joy\n👕 Kiyim\n💻 Elektronika\n🪑 Mebel\n📚 Kitob\n💼 Ish\n🔧 Xizmat"
            bot.edit_message_text(help_text, call.message.chat.id, call.message.message_id)
        
        bot.answer_callback_query(call.id)
        
    except Exception as e:
        logger.error(f"Callback error: {e}")
        try:
            bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi")
        except:
            pass

@bot.message_handler(func=lambda message: True)
def handle_ad(message):
    """E'lon qayta ishlash"""
    try:
        text = message.text.strip()
        
        if len(text) < 10:
            bot.reply_to(message, "❌ E'lon juda qisqa. Kamida 10 ta belgi yozing.")
            return
        
        # Processing message
        processing_msg = bot.reply_to(message, "🔄 E'lon tayyorlanmoqda...")
        
        # Kategoriya aniqlash
        category = detect_category(text)
        
        # To'liqlik tekshirish
        if not is_complete_ad(text):
            missing = []
            if not extract_phone(text):
                missing.append("📞 Telefon raqam (+998)")
            if not extract_price(text):
                missing.append("💰 Narx")
            
            bot.edit_message_text(
                f"⚠️ E'lon to'liq emas!\n\nEtishmayotgan ma'lumotlar:\n" + "\n".join(missing) + "\n\nTo'liq ma'lumot bilan qayta yuboring.",
                processing_msg.chat.id, processing_msg.message_id
            )
            return
        
        # Formatlash
        formatted_text = format_ad(text, category)
        
        # Kanalga yuborish yoki private yuborish
        channel_success = False
        try:
            # Birinchi kanal ID ni tekshirish
            chat = bot.get_chat(CHANNEL_ID)
            # Kanalga yuborish
            bot.send_message(CHANNEL_ID, formatted_text)
            channel_success = True
        except Exception as channel_error:
            logger.warning(f"Channel posting failed: {channel_error}")
        
        # Natija xabari
        if channel_success:
            bot.edit_message_text(
                f"✅ E'lon muvaffaqiyatli chiqarildi!\n\n📂 Kategoriya: {category}\n🔗 Kanal: {CHANNEL_ID}",
                processing_msg.chat.id, processing_msg.message_id
            )
        else:
            # Kanal ishlamasa, private yuborish
            bot.edit_message_text(
                f"✅ E'lon tayyor!\n\n📂 Kategoriya: {category}\n\n{formatted_text}\n\n⚠️ Kanal muammosi - sizga yuborildi.",
                processing_msg.chat.id, processing_msg.message_id
            )
        
    except Exception as e:
        logger.error(f"Message handling error: {e}")
        try:
            bot.reply_to(message, "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring.")
        except:
            pass

def main():
    """Barqaror bot ishga tushirish"""
    print("🚀 E'lon AGI Bot ishga tushmoqda...")
    
    retry_count = 0
    max_retries = 3
    
    while retry_count < max_retries:
        try:
            # Bot test
            me = bot.get_me()
            print(f"✅ Bot ulanishi: @{me.username}")
            
            # Webhook o'chirish
            try:
                bot.remove_webhook()
                print("✅ Webhook o'chirildi")
                time.sleep(1)
            except:
                pass
            
            # Kanal test (ixtiyoriy - xatolik bo'lsa ham davom etadi)
            try:
                chat = bot.get_chat(CHANNEL_ID)
                print(f"✅ Kanal topildi: {chat.title}")
            except Exception as e:
                print(f"⚠️ Kanal muammosi: {e}")
                print("💡 Bot private rejimda ishlaydi - e'lonlar foydalanuvchiga yuboriladi")
            
            # Polling boshlash
            print("🤖 Bot ishga tushdi. Ctrl+C bilan to'xtatish...")
            bot.infinity_polling(
                timeout=10,
                long_polling_timeout=5,
                none_stop=True,
                interval=2
            )
            break
            
        except telebot.apihelper.ApiTelegramException as e:
            error_code = str(e)
            if "400" in error_code:
                print(f"❌ 400 xatolik: {e}")
                if "webhook" in error_code.lower():
                    try:
                        bot.remove_webhook()
                        print("🔧 Webhook majburiy o'chirildi")
                        time.sleep(3)
                        continue
                    except:
                        pass
                break
            elif "409" in error_code:
                print("⚠️ Bot conflict - 30 soniya kutish...")
                time.sleep(30)
            else:
                print(f"❌ Telegram API xatosi: {e}")
            
            retry_count += 1
            if retry_count < max_retries:
                wait_time = 5 * retry_count
                print(f"🔄 {wait_time} soniyadan keyin qayta urinish... ({retry_count}/{max_retries})")
                time.sleep(wait_time)
                
        except KeyboardInterrupt:
            print("\n🛑 Bot to'xtatildi")
            break
            
        except Exception as e:
            print(f"❌ Kutilmagan xatolik: {e}")
            retry_count += 1
            if retry_count < max_retries:
                print(f"🔄 5 soniyadan keyin qayta urinish... ({retry_count}/{max_retries})")
                time.sleep(5)
    
    if retry_count >= max_retries:
        print("❌ Bot ishga tushmadi. Token yoki internet ulanishini tekshiring")

if __name__ == "__main__":
    main()