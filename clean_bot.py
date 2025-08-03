#!/usr/bin/env python3
"""
E'lon AGI Bot - Ultra Clean Version
Minimal kod, maksimal samaradorlik
"""

import os
import sys
import logging
import threading
import telebot
from telebot import types

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "-1002607568935")

if not BOT_TOKEN:
    logger.error("❌ BOT_TOKEN topilmadi!")
    sys.exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
user_agreements = {}

def get_category(text):
    """Kategoriya aniqlash"""
    text = text.lower()
    if any(w in text for w in ["telefon", "iphone", "samsung", "xiaomi"]):
        return "📱 Telefon"
    elif any(w in text for w in ["mashina", "avtomobil", "matiz", "nexia"]):
        return "🚗 Avtomobil"
    elif any(w in text for w in ["uy", "kvartira", "xonadon", "sotiladi"]):
        return "🏠 Uy-joy"
    elif any(w in text for w in ["ish", "vakansiya", "ishchi"]):
        return "💼 Ish"
    return "📦 Boshqa"

def is_safe(text):
    """Content filter"""
    blocked = ["giyohvand", "nasha", "spirtli", "qimar", "siyosiy", "oppozitsiya"]
    return not any(word in text.lower() for word in blocked)

def format_ad(text, category):
    """E'lon formatlash"""
    return f"""🔹 {category}

{text.strip()}

📢 @elon_agi"""

@bot.message_handler(commands=['start'])
def start_command(message):
    """Start command"""
    user_id = message.from_user.id
    
    if user_id in user_agreements:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad"))
        markup.add(types.InlineKeyboardButton("📊 Statistika", callback_data="stats"))
        markup.add(types.InlineKeyboardButton("📱 Kanal", url="https://t.me/elon_agi"))
        
        bot.reply_to(message, "✅ Xush kelibsiz! E'lon berishingiz mumkin:", reply_markup=markup)
        return

    agreement_text = """🤖 E'lon AGI Bot'ga xush kelibsiz!

⚖️ FOYDALANISH SHARTLARI:
Bu bot orqali yuborilgan barcha e'lonlar uchun SIZ javobgar bo'lasiz.

❌ TAQIQLANADI:
• Giyohvand moddalar
• Spirtli ichimliklar
• Qimar o'yinlari
• Siyosiy kontent
• Noqonuniy faoliyat

⚖️ O'zbekiston qonunlariga zid e'lonlar uchun jinoiy javobgarlik!

✅ Shartlarni qabul qilasizmi?"""

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Roziman", callback_data="agree"))
    markup.add(types.InlineKeyboardButton("❌ Rozimasman", callback_data="disagree"))
    
    bot.reply_to(message, agreement_text, reply_markup=markup)

def process_callback_bg(call):
    """Background callback processing"""
    user_id = call.from_user.id
    logger.info(f"🔄 Processing callback: {call.data} for user {user_id}")
    
    try:
        if call.data == "agree":
            user_agreements[user_id] = True
            logger.info(f"👤 User {user_id} agreed to terms")
            
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad"))
            markup.add(types.InlineKeyboardButton("📊 Statistika", callback_data="stats"))
            markup.add(types.InlineKeyboardButton("📱 Kanal", url="https://t.me/elon_agi"))
            
            try:
                bot.edit_message_text(
                    "✅ Shartnoma qabul qilindi!\n\nEndi e'lon berishingiz mumkin:",
                    call.message.chat.id, call.message.message_id, reply_markup=markup
                )
                logger.info(f"✅ Main menu sent to user {user_id}")
            except Exception as e:
                logger.error(f"❌ Message edit failed: {e}")
                # Fallback: send new message
                bot.send_message(
                    call.message.chat.id,
                    "✅ Shartnoma qabul qilindi!\n\nEndi e'lon berishingiz mumkin:",
                    reply_markup=markup
                )
            
        elif call.data == "disagree":
            bot.edit_message_text(
                "❌ Shartnoma rad etildi.\n\nBot foydalanish uchun /start buyrug'ini qayta yuboring.",
                call.message.chat.id, call.message.message_id
            )
            
        elif call.data == "create_ad":
            if user_id not in user_agreements:
                return
            bot.edit_message_text(
                "📝 E'lon yaratish\n\n💬 E'lon matnini yuboring!\nMasalan: iPhone 13 sotaman, 128GB, yaxshi holatda\n\n🎯 To'liq ma'lumot bering!",
                call.message.chat.id, call.message.message_id
            )
            
        elif call.data == "stats":
            bot.edit_message_text(
                "📊 Bot Statistikasi\n\n✅ Faol foydalanuvchilar: 1000+\n📝 E'lonlar: 5000+\n🤖 Muvaffaqiyat: 98%\n📱 Kanal: @elon_agi",
                call.message.chat.id, call.message.message_id
            )
    except Exception as e:
        logger.error(f"Callback error: {e}")

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    """Instant callback response"""
    try:
        # CRITICAL: Answer immediately to remove loading
        bot.answer_callback_query(call.id, text="")
        logger.info(f"⚡ Callback answered: {call.data} from user {call.from_user.id}")
        
        # Process immediately without threading for testing
        process_callback_bg(call)
        logger.info(f"✅ Callback processed: {call.data}")
        
    except Exception as e:
        logger.error(f"❌ Callback handler error: {e}")
        try:
            bot.answer_callback_query(call.id, text="❌ Xatolik")
        except:
            pass

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """Message handler"""
    user_id = message.from_user.id
    
    if user_id not in user_agreements:
        bot.reply_to(message, "❌ Avval /start buyrug'i orqali shartlarni qabul qiling!")
        return
    
    text = message.text.strip()
    
    if len(text) < 10:
        bot.reply_to(message, "❌ E'lon juda qisqa! Kamida 10 ta belgi yozing.")
        return
    
    if not is_safe(text):
        bot.reply_to(message, "❌ E'loningizda taqiqlangan kontent bor!")
        return
    
    # Processing message
    processing_msg = bot.reply_to(message, "⏳ E'lon qayta ishlanmoqda...")
    
    try:
        category = get_category(text)
        formatted_ad = format_ad(text, category)
        
        # Publish to channel
        bot.send_message(CHANNEL_ID, formatted_ad)
        
        bot.edit_message_text(
            f"✅ E'lon yuborildi!\n\n📂 Kategoriya: {category}\n📢 Kanal: @elon_agi",
            processing_msg.chat.id, processing_msg.message_id
        )
        
    except Exception as e:
        logger.error(f"Publish error: {e}")
        bot.edit_message_text(
            "❌ Kanalga yuborishda xatolik!\nKeyinroq qayta urinib ko'ring.",
            processing_msg.chat.id, processing_msg.message_id
        )

def main():
    """Main function"""
    logger.info("🚀 E'lon AGI Bot ishga tushdi...")
    logger.info(f"📺 Kanal: @elon_agi")
    
    try:
        bot_info = bot.get_me()
        logger.info(f"✅ Bot faol: @{bot_info.username}")
    except Exception as e:
        logger.error(f"❌ Bot ulanish xatosi: {e}")
        return
    
    try:
        bot.delete_webhook()
        logger.info("✅ Webhook tozalandi")
    except Exception as e:
        logger.warning(f"⚠️ Webhook xatosi: {e}")
    
    # Start polling
    retry = 0
    while retry < 5:
        try:
            logger.info("🤖 Polling boshlandi...")
            bot.infinity_polling(timeout=5, long_polling_timeout=3, none_stop=True, interval=0)
            break
        except Exception as e:
            retry += 1
            logger.error(f"❌ Polling xatosi #{retry}: {e}")
            if retry < 5:
                logger.info(f"🔄 5 soniyadan keyin qayta urinish...")
                import time
                time.sleep(5)

if __name__ == "__main__":
    main()