#!/usr/bin/env python3
"""
E'lon AGI Bot - Koyeb Deployment Version
Koyeb platformasi uchun maxsus optimizatsiya qilingan
"""

import os
import sys
import time
import logging
import threading
from datetime import datetime

# Environment variables from Koyeb
BOT_TOKEN = os.environ.get("BOT_TOKEN") or "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ"
CHANNEL_ID = os.environ.get("CHANNEL_ID") or "-1002607568935"
PORT = int(os.environ.get("PORT", 8000))

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('koyeb_bot.log')
    ]
)
logger = logging.getLogger(__name__)

try:
    import telebot
    from telebot import types
    logger.info("✅ PyTeleBot library imported successfully")
except ImportError as e:
    logger.error(f"❌ PyTeleBot import failed: {e}")
    sys.exit(1)

# Bot initialization
try:
    bot = telebot.TeleBot(BOT_TOKEN, threaded=True)
    logger.info(f"✅ Bot Token: {BOT_TOKEN[:20]}...")
    logger.info(f"✅ Channel: {CHANNEL_ID}")
    logger.info(f"✅ Port: {PORT}")
except Exception as e:
    logger.error(f"❌ Bot initialization failed: {e}")
    sys.exit(1)

# Global states
user_states = {}
user_data = {}
user_photos = {}
user_agreements = {}

# AGI modules (optional) - defining functions first
def format_ad_text_fallback(text):
    """Fallback AGI formatting"""
    return format_text_basic(text)

def is_content_allowed_fallback(text):
    """Basic content filtering"""
    blocked_words = ['narkotik', 'qurol', 'odam savdosi', 'pornografiya']
    text_lower = text.lower()
    return not any(word in text_lower for word in blocked_words)

# AGI modules (optional)
AGI_AVAILABLE = False
try:
    from agi_core.tahrir import format_ad_text
    from agi_core.filters import is_content_allowed
    from agi_core.profil import get_user_profile, create_user_profile, update_user_trust
    AGI_AVAILABLE = True
    logger.info("✅ AGI modules loaded successfully")
except ImportError:
    logger.warning("⚠️ AGI modules not available, using basic mode")
    format_ad_text = format_ad_text_fallback
    is_content_allowed = is_content_allowed_fallback

def reset_user_session(user_id):
    """User session reset"""
    if user_id in user_states:
        del user_states[user_id]
    if user_id in user_data:
        del user_data[user_id]
    if user_id in user_photos:
        del user_photos[user_id]

def format_text_basic(text):
    """Basic text formatting without AGI"""
    cleaned = text.strip()
    
    # Basic category detection
    categories = {
        'avtomobil': ['mashina', 'avto', 'mator', 'bmw', 'mercedes', 'toyota', 'chevrolet', 'nexia', 'matiz', 'spark'],
        'telefon': ['telefon', 'iphone', 'samsung', 'xiaomi', 'phone', 'smartfon'],
        'uy-joy': ['uy', 'hovli', 'xonadon', 'kvartira', 'yer', 'sotiladi', 'ijaraga'],
        'kiyim': ['kiyim', 'futbolka', 'ko\'ylak', 'shim', 'oyoq kiyim'],
        'xizmat': ['xizmat', 'ish', 'dars', 'o\'qitish', 'ta\'mir', 'beraman']
    }
    
    detected_category = 'boshqa'
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword.lower() in cleaned.lower():
                detected_category = category
                break
    
    # Category emojis
    category_emojis = {
        'avtomobil': '🚗',
        'telefon': '📱', 
        'uy-joy': '🏠',
        'kiyim': '👕',
        'xizmat': '🔧',
        'boshqa': '📦'
    }
    
    # Format output
    formatted = f"""{category_emojis.get(detected_category, '📦')} {detected_category.upper()}
━━━━━━━━━━━━━━━━━━━━

📝 Tavsif:
{cleaned}

⚡ Formatlanish: Basic mode
📞 Aloqa: @elon_agi"""
    
    return formatted

# Web server for Koyeb health check
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            status = {
                'status': 'healthy',
                'bot_status': 'running',
                'timestamp': datetime.now().isoformat(),
                'channel_id': CHANNEL_ID,
                'agi_available': AGI_AVAILABLE
            }
            
            self.wfile.write(json.dumps(status).encode())
        elif self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head><title>E'lon AGI Bot - Koyeb</title></head>
            <body>
                <h1>🤖 E'lon AGI Bot</h1>
                <p><strong>Status:</strong> ✅ Running on Koyeb</p>
                <p><strong>Channel:</strong> @elon_agi</p>
                <p><strong>AGI:</strong> {'✅ Available' if AGI_AVAILABLE else '⚠️ Basic Mode'}</p>
                <p><strong>Time:</strong> {datetime.now()}</p>
                <hr>
                <p>Bot Telegram'da faol ishlayapti!</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress HTTP logs
        pass

def start_web_server():
    """Start web server for Koyeb"""
    try:
        server = HTTPServer(('0.0.0.0', PORT), HealthHandler)
        logger.info(f"🌐 Web server started on port {PORT}")
        server.serve_forever()
    except Exception as e:
        logger.error(f"❌ Web server error: {e}")

# Agreement system
@bot.callback_query_handler(func=lambda call: call.data in ["accept_terms", "reject_terms"])
def handle_agreement(call):
    user_id = call.from_user.id
    
    if call.data == "accept_terms":
        user_agreements[user_id] = True
        
        welcome_text = """✅ SHARTNOMA QABUL QILINDI!
━━━━━━━━━━━━━━━━━━━━

🚀 E'lon AGI Botga Xush Kelibsiz!

🧠 Qobiliyatlar:
• Aqlli matn tahrirlash
• Avtomatik kategoriya aniqlash  
• Professional formatlash
• Rasm qo'shish (2 tagacha)

📝 E'lon yaratish:
Matn yuboring va bot uni professional formatda tayyorlaydi!

💡 Misol: "iPhone 13 sotaman, 5 million, yangi"

🔰 Boshlash uchun matn yuboring!"""
        
        bot.edit_message_text(
            welcome_text,
            call.message.chat.id,
            call.message.message_id
        )
        
    else:
        reject_text = """❌ SHARTNOMA RAD ETILDI
━━━━━━━━━━━━━━━━━━━━

🚫 Bot ishlatish uchun shartnomani qabul qilish majburiy.

⚖️ Sabab: Qonuniy himoya va xavfsizlik

🔄 Qayta urinish: /start"""
        
        bot.edit_message_text(
            reject_text,
            call.message.chat.id,
            call.message.message_id
        )

# Start command
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    
    if user_id not in user_agreements:
        agreement_text = """⚖️ MAJBURIY SHARTNOMA VA OGOHLANTIRISH
━━━━━━━━━━━━━━━━━━━━

🚨 DIQQAT: Jinoiy javobgarlik!

📋 Quyidagi e'lonlar QATTIQ TAQIQLANGAN:
❌ Narkotik moddalar
❌ Qurol va portlovchi moddalar  
❌ Odam savdosi va trafficking
❌ Siyosiy propaganda
❌ 18+ kontent va pornografiya
❌ Firibgarlik va aldash

⚖️ JINOIY JAVOBGARLIK:
Bu kabi e'lonlar uchun O'zbekiston Respublikasi qonunlariga muvofiq jinoiy javobgarlik tahdidi mavjud.

✅ Faqat qonuniy mahsulot va xizmatlar!

📞 Yordam: @elon_agi
👮‍♂️ Xavfsizlik: AGI monitoring faol

Davom etish orqali siz ushbu shartlarni to'liq qabul qilasiz."""
        
        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton("✅ Qabul qilaman", callback_data="accept_terms"),
            types.InlineKeyboardButton("❌ Rad etaman", callback_data="reject_terms")
        )
        
        bot.send_message(message.chat.id, agreement_text, reply_markup=markup)
        return
    
    # User already agreed
    welcome_text = """🚀 E'lon AGI Botga Qaytdingiz!
━━━━━━━━━━━━━━━━━━━━

🧠 AGI qobiliyatlari tayyorsiz:
• Aqlli matn tahrirlash
• Professional formatlash  
• Kategoriya aniqlash
• Rasm qo'shish (2 tagacha)

📝 E'lon yaratish uchun matn yuboring!

💡 Misol: "Chevrolet Matiz sotiladi, 2010 yil, 18000$, yaxshi holatda"
"""
    
    bot.send_message(message.chat.id, welcome_text)

# Text message handler
@bot.message_handler(content_types=['text'])
def handle_text_message(message):
    user_id = message.from_user.id
    
    # Agreement check
    if user_id not in user_agreements:
        bot.reply_to(message, "⚠️ Avval /start dan shartnomani qabul qiling!")
        return
    
    text = message.text.strip()
    
    # Content filtering
    if AGI_AVAILABLE:
        if not is_content_allowed(text):
            warning_msg = """🚫 TAQIQLANGAN KONTENT ANIQLANDI!
━━━━━━━━━━━━━━━━━━━━

❌ Sizning e'loningiz taqiqlangan kategoriyaga kiradi.

⚖️ Ogohlantirish: Jinoiy javobgarlik!

🔄 Qayta urinish: Qonuniy mahsulot e'lonini yuboring."""
            
            bot.reply_to(message, warning_msg)
            return
    
    # Format text
    if AGI_AVAILABLE:
        try:
            formatted_text = format_ad_text(text)
        except:
            formatted_text = format_text_basic(text)
    else:
        formatted_text = format_text_basic(text)
    
    # Save user data
    user_data[user_id] = {
        'original_text': text,
        'formatted_text': formatted_text
    }
    
    # Show formatted result with options
    result_msg = f"""✅ E'LON TAYYORLANDI!
━━━━━━━━━━━━━━━━━━━━

{formatted_text}

━━━━━━━━━━━━━━━━━━━━

🎯 Keyingi qadamni tanlang:"""
    
    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton("📷 Rasm qo'shish", callback_data="add_photos"),
        types.InlineKeyboardButton("🚀 Darhol chiqarish", callback_data="publish_now")
    )
    
    bot.reply_to(message, result_msg, reply_markup=markup)

# Photo and publish handlers
@bot.callback_query_handler(func=lambda call: call.data in ["add_photos", "publish_now"])
def handle_photo_callback(call):
    user_id = call.from_user.id
    
    if call.data == "add_photos":
        user_states[user_id] = "waiting_for_photos"
        
        photo_msg = """📸 RASM YUKLASH
━━━━━━━━━━━━━━━━━━━━

📷 Ko'rsatma:
• Maximum 2 ta rasm yuklang
• Yuqori sifatli rasmlar tanlang
• Har bir rasmni alohida yuboring

📊 Joriy holat:
• Yuklangan: 0/2
• E'lon matni: ✅ Tayyor

📤 Rasmlarni yuborishni boshlang!"""
        
        bot.edit_message_text(
            photo_msg,
            call.message.chat.id,
            call.message.message_id
        )
        
    elif call.data == "publish_now":
        try:
            user_ad_data = user_data.get(user_id, {})
            formatted_text = user_ad_data.get('formatted_text', '')
            
            # Clean HTML tags for channel
            clean_text = formatted_text.replace('<b>', '').replace('</b>', '')
            channel_message = bot.send_message(CHANNEL_ID, clean_text)
            
            success_msg = """✅ E'LON CHIQARILDI!
━━━━━━━━━━━━━━━━━━━━

🎯 Status: Kanalga muvaffaqiyatli yuborildi
📺 Kanal: @elon_agi
📷 Rasmlar: Yo'q
⚡ Tezlik: Zudlik bilan

🔗 E'lonni ko'rish: @elon_agi kanalida

💡 Keyingi e'lon: /start"""
            
            bot.edit_message_text(
                success_msg,
                call.message.chat.id,
                call.message.message_id
            )
            
            reset_user_session(user_id)
            
        except Exception as e:
            error_msg = f"""❌ Kanalga yuborishda xato

🔧 Xato: {str(e)}
📞 Yordam: @elon_agi"""
            
            bot.edit_message_text(
                error_msg,
                call.message.chat.id,
                call.message.message_id
            )

# Photo handler
@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    user_id = message.from_user.id
    
    if user_states.get(user_id) != "waiting_for_photos":
        bot.reply_to(message, "❌ Avval /start dan e'lon yaratishni boshlang!")
        return
    
    if user_id not in user_photos:
        user_photos[user_id] = []
    
    if len(user_photos[user_id]) >= 2:
        bot.reply_to(message, "⚠️ Maximum 2 ta rasm yuklash mumkin!")
        return
    
    photo = message.photo[-1]
    user_photos[user_id].append({
        'file_id': photo.file_id,
        'file_size': photo.file_size
    })
    
    current_count = len(user_photos[user_id])
    
    if current_count < 2:
        continue_msg = f"""📸 RASM YUKLANDI!
━━━━━━━━━━━━━━━━━━━━

✅ Yuklangan: {current_count}/2
📊 Holat: Davom etish mumkin

🎯 2 xil tanlov:
• Yana 1 ta rasm yuklang
• Yoki chiqarish tugmasini bosing"""
        
        markup = types.InlineKeyboardMarkup()
        markup.row(types.InlineKeyboardButton("🚀 Chiqarish", callback_data="publish_with_photos"))
        
        bot.reply_to(message, continue_msg, reply_markup=markup)
        
    else:
        ready_msg = f"""✅ 2 TA RASM YUKLANDI!
━━━━━━━━━━━━━━━━━━━━

📷 Rasmlar: {current_count}/2 (To'liq)
🎯 E'lon: Chiqarishga tayyor

🚀 E'lonni kanalga chiqarish uchun tugmani bosing:"""
        
        markup = types.InlineKeyboardMarkup()
        markup.row(types.InlineKeyboardButton("🚀 Rasmlar bilan chiqarish", callback_data="publish_with_photos"))
        
        bot.reply_to(message, ready_msg, reply_markup=markup)

# Publish with photos
@bot.callback_query_handler(func=lambda call: call.data == "publish_with_photos")
def publish_with_photos(call):
    user_id = call.from_user.id
    
    try:
        user_ad_data = user_data.get(user_id, {})
        user_imgs = user_photos.get(user_id, [])
        formatted_text = user_ad_data.get('formatted_text', '')
        
        if not user_imgs:
            bot.answer_callback_query(call.id, "❌ Rasmlar topilmadi!")
            return
        
        # Clean HTML tags for channel
        clean_text = formatted_text.replace('<b>', '').replace('</b>', '')
        
        if len(user_imgs) == 1:
            channel_message = bot.send_photo(
                CHANNEL_ID,
                user_imgs[0]['file_id'],
                caption=clean_text
            )
        else:
            media = []
            for i, img in enumerate(user_imgs):
                if i == 0:
                    media.append(types.InputMediaPhoto(img['file_id'], caption=clean_text))
                else:
                    media.append(types.InputMediaPhoto(img['file_id']))
            
            channel_messages = bot.send_media_group(CHANNEL_ID, media)
            channel_message = channel_messages[0]
        
        success_msg = f"""🎉 RASMLAR BILAN CHIQARILDI!
━━━━━━━━━━━━━━━━━━━━

✅ Status: Kanalga muvaffaqiyatli yuborildi
📺 Kanal: @elon_agi
📷 Rasmlar: {len(user_imgs)} ta
⭐ Formatlanish: AGI professional

🔗 E'lonni ko'rish: @elon_agi kanalida

💡 Keyingi e'lon: /start"""
        
        bot.edit_message_text(
            success_msg,
            call.message.chat.id,
            call.message.message_id
        )
        
        reset_user_session(user_id)
        
    except Exception as e:
        error_msg = f"""❌ Rasmlar bilan chiqarishda xato
        
🔧 Xato: {str(e)}
📞 Yordam: @elon_agi"""
        
        bot.edit_message_text(
            error_msg,
            call.message.chat.id,
            call.message.message_id
        )

def main():
    """Main function"""
    logger.info("🚀 E'lon AGI Bot - Koyeb version starting...")
    logger.info(f"🌐 Environment: Koyeb Cloud")
    logger.info(f"🔧 AGI Available: {AGI_AVAILABLE}")
    logger.info(f"📞 Bot Token: {BOT_TOKEN[:20]}...")
    logger.info(f"📺 Channel: {CHANNEL_ID}")
    logger.info(f"🌐 Web Port: {PORT}")
    
    # Start web server in separate thread
    web_thread = threading.Thread(target=start_web_server, daemon=True)
    web_thread.start()
    logger.info("🌐 Web server thread started")
    
    # Test bot connection
    try:
        bot_info = bot.get_me()
        logger.info(f"✅ Bot connected: @{bot_info.username}")
    except Exception as e:
        logger.error(f"❌ Bot connection failed: {e}")
        sys.exit(1)
    
    # Start bot polling
    logger.info("🔄 Starting bot polling...")
    while True:
        try:
            bot.polling(
                none_stop=True, 
                interval=3,
                timeout=20,
                long_polling_timeout=5,
                restart_on_change=False
            )
        except Exception as e:
            logger.error(f"❌ Polling error: {e}")
            logger.info("🔄 Retrying in 5 seconds...")
            time.sleep(5)

if __name__ == "__main__":
    main()