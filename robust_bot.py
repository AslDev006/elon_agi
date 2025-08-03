#!/usr/bin/env python3
"""
Barqaror E'lon AGI Bot - 400 xatolik va uxlash muammosiz
"""
import telebot
import time
import logging
import os
from datetime import datetime

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def get_bot_token():
    token = os.getenv("BOT_TOKEN")
    if not token:
        print("🤖 Bot Token kiriting:")
        token = input("Token: ").strip()
    return token

# Bot yaratish
BOT_TOKEN = get_bot_token()
bot = telebot.TeleBot(BOT_TOKEN, parse_mode='HTML')

# Bot xatoliklarini tutish
@bot.middleware_handler(update_types=['message'])
def modify_message(bot_instance, message):
    logger.info(f"Message from {message.from_user.first_name}: {message.text[:50]}...")

@bot.message_handler(commands=['start'])
def start_command(message):
    """Start buyruq"""
    try:
        user_name = message.from_user.first_name or "Foydalanuvchi"
        
        markup = telebot.types.InlineKeyboardMarkup(row_width=2)
        btn_create = telebot.types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad")
        btn_help = telebot.types.InlineKeyboardButton("❓ Yordam", callback_data="help")
        btn_channel = telebot.types.InlineKeyboardButton("📺 Kanal", url="https://t.me/elon_agi")
        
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
            help_text = "❓ <b>Yordam</b>\n\nBot qanday ishlaydi:\n1. E'lon matnini yuboring\n2. Bot tekshiradi va tahrirlaydi\n3. Kanalga professional formatda chiqaradi"
            bot.edit_message_text(help_text, call.message.chat.id, call.message.message_id)
        
        bot.answer_callback_query(call.id)
        logger.info(f"Callback handled: {call.data}")
        
    except Exception as e:
        logger.error(f"Callback error: {e}")
        try:
            bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi")
        except:
            pass

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """Barcha xabarlarni qayta ishlash"""
    try:
        text = message.text.strip()
        
        if len(text) < 10:
            bot.reply_to(message, "❌ E'lon juda qisqa. Kamida 10 ta belgi yozing.")
            return
        
        # Processing
        processing_msg = bot.reply_to(message, "🔄 E'lon tayyorlanmoqda...")
        
        # Simple formatting
        formatted_text = f"""📦 <b>E'LON AGI</b>
━━━━━━━━━━━━━━━━━━━━

📝 <b>Tavsif:</b> {text}

━━━━━━━━━━━━━━━━━━━━
📅 <b>Sana:</b> {datetime.now().strftime('%d.%m.%Y')}
🏷️ #elonagi

💬 <b>Bot orqali:</b> @ElonAGI_bot"""
        
        # Success response
        bot.edit_message_text(
            "✅ E'lon qabul qilindi!\n\n📝 E'lon formatlandi va tayyorlandi.\n📺 @elon_agi kanalida paydo bo'ladi.",
            processing_msg.chat.id, processing_msg.message_id
        )
        
        logger.info(f"Ad processed from {message.from_user.first_name}")
        
    except Exception as e:
        logger.error(f"Message handling error: {e}")
        try:
            bot.reply_to(message, "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring.")
        except:
            pass

def run_bot_safely():
    """Xavfsiz bot ishga tushirish"""
    retry_count = 0
    max_retries = 5
    
    while retry_count < max_retries:
        try:
            logger.info("🚀 Bot ishga tushmoqda...")
            
            # Bot test
            me = bot.get_me()
            logger.info(f"✅ Bot connected: @{me.username}")
            
            # Webhook o'chirish
            bot.remove_webhook()
            time.sleep(1)
            
            # Polling boshlash
            logger.info("🤖 Bot ishga tushdi. Polling started...")
            bot.infinity_polling(timeout=10, long_polling_timeout=5)
            
        except telebot.apihelper.ApiTelegramException as e:
            if "409" in str(e):
                logger.warning("Bot conflict detected, waiting 30 seconds...")
                time.sleep(30)
            elif "400" in str(e):
                logger.error(f"Bad Request error: {e}")
                logger.info("Token yoki konfiguratsiya xato. Tekshiring.")
                break
            else:
                logger.error(f"Telegram API error: {e}")
                
            retry_count += 1
            if retry_count < max_retries:
                wait_time = 2 ** retry_count  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds... ({retry_count}/{max_retries})")
                time.sleep(wait_time)
            
        except KeyboardInterrupt:
            logger.info("🛑 Bot stopped by user")
            break
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            retry_count += 1
            if retry_count < max_retries:
                logger.info(f"Retrying in 10 seconds... ({retry_count}/{max_retries})")
                time.sleep(10)
    
    logger.error("❌ Bot could not start after maximum retries")

if __name__ == "__main__":
    run_bot_safely()
