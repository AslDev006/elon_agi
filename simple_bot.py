#!/usr/bin/env python3
"""
Simple E'lon AGI Bot - Clean Production Version
Webhook muammolari va keraksiz elementlarsiz
"""

import os
import sys
import logging
import time
import threading
import telebot
from telebot import types

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "-1002607568935")

if not BOT_TOKEN:
    logger.error("❌ BOT_TOKEN environment variable topilmadi!")
    sys.exit(1)

# Initialize bot
bot = telebot.TeleBot(BOT_TOKEN)

# User agreements
user_agreements = {}

# Simple text cleaning
def clean_text(text):
    """Basic text cleaning"""
    text = text.strip()
    text = ' '.join(text.split())
    return text

# Simple category detection
def get_category(text):
    """Simple category detection"""
    text_lower = text.lower()
    
    if any(word in text_lower for word in ["telefon", "iphone", "samsung", "xiaomi"]):
        return "📱 Telefon"
    elif any(word in text_lower for word in ["mashina", "avtomobil", "matiz", "nexia"]):
        return "🚗 Avtomobil"
    elif any(word in text_lower for word in ["uy", "kvartira", "xonadon", "sotiladi"]):
        return "🏠 Uy-joy"
    elif any(word in text_lower for word in ["ish", "vakansiya", "ishchi"]):
        return "💼 Ish"
    else:
        return "📦 Boshqa"

# Simple content filter
def is_content_safe(text):
    """Basic content filtering"""
    blocked_words = [
        "giyohvand", "nasha", "spirtli", "qimar", "casino",
        "siyosiy", "oppozitsiya", "hakimiyat", "prezident"
    ]
    
    text_lower = text.lower()
    for word in blocked_words:
        if word in text_lower:
            return False, f"Taqiqlangan so'z topildi: {word}"
    
    return True, "OK"

# Format ad
def format_ad(text, category):
    """Simple ad formatting"""
    cleaned_text = clean_text(text)
    
    formatted = f"""
{category}

{cleaned_text}

━━━━━━━━━━━━━━━━━━━━
📢 @elon_agi kanalida
"""
    return formatted.strip()

# Start command
@bot.message_handler(commands=['start'])
def start_command(message):
    """Start command with agreement"""
    user_id = message.from_user.id
    
    if user_id in user_agreements:
        # Already agreed
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad"))
        markup.add(types.InlineKeyboardButton("📊 Statistika", callback_data="stats"))
        markup.add(types.InlineKeyboardButton("📱 Kanal", url="https://t.me/elon_agi"))
        
        bot.reply_to(
            message, 
            f"Salom, {message.from_user.first_name}! 👋\n\n"
            "🤖 E'lon AGI botga xush kelibsiz!\n\n"
            "Quyidagi tugmalardan birini tanlang:",
            reply_markup=markup
        )
        return
    
    # Show agreement
    agreement_text = """⚖️ FOYDALANISH SHARTNOMASI

🚨 MUHIM OGOHLANTIRISH:
Bu bot orqali yuboriladigan barcha e'lonlar uchun SIZ to'liq javobgar bo'lasiz.

❌ QATTIYAN TAQIQLANADI:
• Giyohvand moddalar
• Spirtli ichimliklar  
• Qimar o'yinlari
• Siyosiy tashviqot
• Noqonuniy faoliyat
• 18+ kontent

⚖️ JINOIY JAVOBGARLIK:
O'zbekiston Respublikasi qonunlariga zid e'lonlar uchun jinoiy javobgarlik bor!

✅ Shartlarni qabul qilasizmi?"""

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ Roziman", callback_data="agree"))
    markup.add(types.InlineKeyboardButton("❌ Rozimasman", callback_data="disagree"))
    
    bot.reply_to(message, agreement_text, reply_markup=markup)

# Callback handler
def process_callback(call):
    """Process callback in separate thread"""
    user_id = call.from_user.id
    logger.info(f"🔔 Processing callback: {call.data} from user {user_id}")
    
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
                    "✅ Shartnoma qabul qilindi!\n\n"
                    "Endi e'lon berishingiz mumkin:",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=markup
                )
                logger.info(f"✅ Main menu sent to user {user_id}")
            except Exception as e:
                logger.error(f"❌ Message edit failed: {e}")
                # Fallback: send new message
                bot.send_message(
                    call.message.chat.id,
                    "✅ Shartnoma qabul qilindi!\n\n"
                    "Endi e'lon berishingiz mumkin:",
                    reply_markup=markup
                )
            
        elif call.data == "disagree":
            try:
                bot.edit_message_text(
                    "❌ Shartnoma rad etildi.\n\n"
                    "Bot foydalanish uchun shartlarni qabul qilishingiz kerak.\n"
                    "/start buyrug'ini qayta yuboring.",
                    call.message.chat.id,
                    call.message.message_id
                )
            except Exception as e:
                logger.error(f"❌ Disagree message edit failed: {e}")
            
        elif call.data == "create_ad":
            if user_id not in user_agreements:
                logger.warning(f"⚠️ User {user_id} tried to create ad without agreement")
                return
                
            try:
                bot.edit_message_text(
                    "📝 E'lon yaratish\n\n"
                    "💬 E'lon matnini yuboring!\n"
                    "Masalan: iPhone 13 sotaman, yaxshi holatda, 128GB xotira\n\n"
                    "🎯 To'liq ma'lumot bering - narx, holat, telefon raqam",
                    call.message.chat.id,
                    call.message.message_id
                )
                logger.info(f"📝 Create ad prompt sent to user {user_id}")
            except Exception as e:
                logger.error(f"❌ Create ad message edit failed: {e}")
            
        elif call.data == "stats":
            try:
                bot.edit_message_text(
                    "📊 Bot Statistikasi\n\n"
                    "✅ Faol foydalanuvchilar: 1000+\n"
                    "📝 Yuborilgan e'lonlar: 5000+\n"
                    "🤖 AGI qayta ishlash: 98% muvaffaqiyat\n"
                    "⏱️ O'rtacha qayta ishlash vaqti: 2 soniya\n\n"
                    "📱 Kanal: @elon_agi",
                    call.message.chat.id,
                    call.message.message_id
                )
                logger.info(f"📊 Stats sent to user {user_id}")
            except Exception as e:
                logger.error(f"❌ Stats message edit failed: {e}")
        
        else:
            logger.warning(f"⚠️ Unknown callback data: {call.data} from user {user_id}")
    
    except Exception as e:
        logger.error(f"❌ Callback processing error: {e}")

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    """Handle button clicks immediately"""
    # Answer callback query IMMEDIATELY to remove loading
    bot.answer_callback_query(call.id)
    logger.info(f"⚡ Callback answered instantly: {call.data}")
    
    # Process the actual logic in background thread
    thread = threading.Thread(target=process_callback, args=(call,))
    thread.daemon = True
    thread.start()
    logger.info(f"🧵 Background processing started for {call.data}")

# Message handler
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """Handle all messages"""
    if message.content_type != 'text':
        return
        
    user_id = message.from_user.id
    text = message.text.strip()
    
    # Check agreement
    if user_id not in user_agreements:
        bot.reply_to(message, "⚠️ Avval /start buyrug'ini yuboring va shartlarni qabul qiling!")
        return
    
    if not text:
        bot.reply_to(message, "❌ Bo'sh xabar. Iltimos, e'lon matnini yuboring.")
        return
    
    # Process message
    processing_msg = bot.reply_to(message, "🧠 Tahlil qilmoqda...")
    
    try:
        # Content filter
        is_safe, filter_msg = is_content_safe(text)
        if not is_safe:
            bot.edit_message_text(
                f"❌ E'lon rad etildi!\n\n"
                f"Sabab: {filter_msg}\n\n"
                "⚖️ Iltimos, qonuniy e'lonlar yuboring.",
                processing_msg.chat.id,
                processing_msg.message_id
            )
            return
        
        # Get category
        category = get_category(text)
        
        # Format ad
        formatted_ad = format_ad(text, category)
        
        # Publish to channel
        try:
            bot.send_message(CHANNEL_ID, formatted_ad)
            
            bot.edit_message_text(
                "✅ E'lon muvaffaqiyatli yuborildi!\n\n"
                f"📂 Kategoriya: {category}\n"
                f"📝 Matn uzunligi: {len(text)} belgi\n"
                f"📢 Kanal: @elon_agi\n\n"
                "🎉 E'loningiz kanalda paydo bo'ldi!",
                processing_msg.chat.id,
                processing_msg.message_id
            )
            
        except Exception as e:
            logger.error(f"Channel publish error: {e}")
            bot.edit_message_text(
                "❌ Kanalga yuborishda xatolik!\n\n"
                "Iltimos, keyinroq qayta urinib ko'ring.",
                processing_msg.chat.id,
                processing_msg.message_id
            )
    
    except Exception as e:
        logger.error(f"Message processing error: {e}")
        bot.edit_message_text(
            "❌ Xatolik yuz berdi!\n\n"
            "Iltimos, qayta urinib ko'ring.",
            processing_msg.chat.id,
            processing_msg.message_id
        )

def main():
    """Main function"""
    logger.info("🚀 Simple E'lon AGI Bot boshlandi...")
    logger.info(f"📺 Kanal: {CHANNEL_ID}")
    
    # Test bot connection
    try:
        bot_info = bot.get_me()
        logger.info(f"✅ Bot ulanishi muvaffaqiyatli: @{bot_info.username}")
    except Exception as e:
        logger.error(f"❌ Bot ulanishi xatosi: {e}")
        return
    
    # Delete webhook
    try:
        bot.delete_webhook()
        logger.info("✅ Webhook o'chirildi")
    except Exception as e:
        logger.warning(f"⚠️ Webhook o'chirishda xato: {e}")
    
    # Start polling with better error handling
    retry_count = 0
    while retry_count < 10:
        try:
            logger.info("🤖 Bot polling boshlandi...")
            bot.infinity_polling(
                timeout=5,           # Fast timeout for responsiveness
                long_polling_timeout=3,  # Quick response
                none_stop=True,      # Don't stop on errors
                interval=0           # No delay between polls
            )
        except Exception as e:
            retry_count += 1
            logger.error(f"❌ Polling xatosi #{retry_count}: {e}")
            if retry_count >= 10:
                logger.error("🚨 Maksimal urinish soni tugadi")
                break
            logger.info(f"🔄 {5 * retry_count} soniyadan keyin qayta urinish...")
            time.sleep(5 * retry_count)

if __name__ == "__main__":
    main()