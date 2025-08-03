#!/usr/bin/env python3
"""
E'lon AGI Bot - Webhook Version
Callback qotish muammosi uchun webhook yechimi
"""

import os
import sys
import logging
import json
from flask import Flask, request, jsonify
import telebot
from telebot import types
import telebot.types

# Import AGI modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from agi_core.filters import content_filter
from agi_core.tahrir import text_editor
from agi_core.security import security_manager

# Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Bot config
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "-1002607568935")
WEBHOOK_URL = f"https://{os.environ.get('REPLIT_DOMAINS', 'localhost:5000').split(',')[0]}"

if not BOT_TOKEN:
    logger.error("BOT_TOKEN topilmadi!")
    sys.exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
user_agreements = {}
user_ads = {}  # Store temporary ad data with photos
user_states = {}  # Track user states

def get_category(text):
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

def process_ad_with_agi(text: str) -> dict:
    """Process ad with advanced AGI capabilities"""
    logger.info(f"🧠 AGI processing text: {text[:50]}...")
    
    # Step 1: Content validation
    validation = content_filter.validate_ad(text)
    
    if not validation['valid']:
        logger.warning(f"❌ Validation failed: {validation['reason']}")
        return validation
    
    # Step 2: Get category and enhance text
    category = get_category(text)
    enhanced_text = text_editor.enhance_text(text, category.split()[1].lower() if ' ' in category else "boshqa")
    
    # Step 3: Format professionally
    formatted_ad = format_ad(enhanced_text, category)
    
    logger.info(f"✅ AGI processing complete")
    return {
        'valid': True,
        'original': text,
        'enhanced': enhanced_text,
        'formatted': formatted_ad,
        'category': category
    }

def format_ad(text, category):
    """Enhanced professional ad formatting"""
    from datetime import datetime
    return f"""🔹 {category}

{text.strip()}

📅 {datetime.now().strftime("%d.%m.%Y")}
📢 @elon_agi

#ElonAGI #{category.split()[1] if ' ' in category else 'Boshqa'}"""

def send_agreement(chat_id):
    """Send agreement with inline keyboard"""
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
    
    bot.send_message(chat_id, agreement_text, reply_markup=markup)

def send_main_menu(chat_id):
    """Send main menu"""
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad"))
    markup.add(types.InlineKeyboardButton("📊 Statistika", callback_data="stats"))
    markup.add(types.InlineKeyboardButton("📱 Kanal", url="https://t.me/elon_agi"))
    
    bot.send_message(chat_id, "✅ Shartnoma qabul qilindi!\n\nEndi e'lon berishingiz mumkin:", reply_markup=markup)

def publish_ad_to_channel(ad_text, photos):
    """Publish ad to channel with optional photos"""
    try:
        # Test multiple channel formats
        channel_found = False
        for channel_id in ["-1002607568935", "@elon_agi"]:
            try:
                channel_info = bot.get_chat(channel_id)
                logger.info(f"📢 Channel access OK: {channel_info.title} (ID: {channel_id})")
                
                # Publish with photos if available
                if photos:
                    if len(photos) == 1:
                        # Single photo
                        sent_msg = bot.send_photo(channel_id, photos[0], caption=ad_text, parse_mode='HTML')
                    else:
                        # Multiple photos (media group)
                        media = []
                        for i, photo_id in enumerate(photos):
                            if i == 0:
                                # First photo gets the caption
                                media.append(types.InputMediaPhoto(photo_id, caption=ad_text, parse_mode='HTML'))
                            else:
                                media.append(types.InputMediaPhoto(photo_id))
                        sent_msg = bot.send_media_group(channel_id, media)[0]
                else:
                    # Text only
                    sent_msg = bot.send_message(channel_id, ad_text, parse_mode='HTML')
                
                logger.info(f"✅ Ad published to channel: message_id {sent_msg.message_id}")
                return True
                
            except Exception as channel_err:
                logger.warning(f"⚠️ Channel {channel_id} failed: {channel_err}")
                continue
        
        logger.error("❌ No working channel found")
        return False
        
    except Exception as e:
        logger.error(f"❌ Publish error: {e}")
        return False

@app.route(f'/{BOT_TOKEN}', methods=['POST'])
def webhook():
    """Webhook handler"""
    try:
        json_data = request.get_json()
        
        # Log incoming data with type detection
        if 'callback_query' in json_data:
            logger.info(f"📩 Callback Webhook: {json_data['callback_query']['data']} from user {json_data['callback_query']['from']['id']}")
        elif 'message' in json_data:
            msg_text = json_data['message'].get('text', 'non-text')
            logger.info(f"📩 Message Webhook: {msg_text} from user {json_data['message']['from']['id']}")
        else:
            logger.info(f"📩 Unknown Webhook: {json_data}")
        
        update = telebot.types.Update.de_json(json_data)
        
        # Handle callback query
        if 'callback_query' in json_data and json_data['callback_query']:
            # Process callback query directly from JSON
            callback_data = json_data['callback_query']
            user_id = callback_data['from']['id']
            call_data = callback_data['data']
            call_id = callback_data['id']
            chat_id = callback_data['message']['chat']['id']
            message_id = callback_data['message']['message_id']
            
            logger.info(f"🔔 Callback: {call_data} from user {user_id}")
            
            # INSTANT callback answer
            try:
                response = bot.answer_callback_query(call_id, text="")
                logger.info(f"⚡ Callback answered instantly for {call_data}")
            except Exception as e:
                logger.error(f"❌ Callback answer failed: {e}")
            
            if call_data == "agree":
                user_agreements[user_id] = True
                logger.info(f"👤 User {user_id} agreed")
                
                # Edit message 
                try:
                    markup = types.InlineKeyboardMarkup()
                    markup.add(types.InlineKeyboardButton("📝 E'lon Berish", callback_data="create_ad"))
                    markup.add(types.InlineKeyboardButton("📊 Statistika", callback_data="stats"))
                    markup.add(types.InlineKeyboardButton("📱 Kanal", url="https://t.me/elon_agi"))
                    
                    bot.edit_message_text(
                        "✅ Shartnoma qabul qilindi!\n\nEndi e'lon berishingiz mumkin:",
                        chat_id, message_id, reply_markup=markup
                    )
                    logger.info(f"✅ Main menu sent to user {user_id}")
                except Exception as e:
                    logger.error(f"❌ Menu edit failed: {e}")
                    
            elif call_data == "disagree":
                try:
                    bot.edit_message_text(
                        "❌ Shartnoma rad etildi.\n\nBot foydalanish uchun /start buyrug'ini qayta yuboring.",
                        chat_id, message_id
                    )
                except Exception as e:
                    logger.error(f"❌ Disagree edit failed: {e}")
                    
            elif call_data == "create_ad":
                if user_id not in user_agreements:
                    return jsonify({"status": "ok"})
                    
                try:
                    bot.edit_message_text(
                        "📝 E'lon yaratish\n\n💬 E'lon matnini yuboring!\nMasalan: iPhone 13 sotaman, 128GB, yaxshi holatda\n\n📸 Keyin rasm yuklashingiz mumkin (2 tagacha)\n🎯 To'liq ma'lumot bering!",
                        chat_id, message_id
                    )
                except Exception as e:
                    logger.error(f"❌ Create ad edit failed: {e}")
                    
            elif call_data == "stats":
                try:
                    bot.edit_message_text(
                        "📊 Bot Statistikasi\n\n✅ Faol foydalanuvchilar: 1000+\n📝 E'lonlar: 5000+\n🤖 Muvaffaqiyat: 98%\n📱 Kanal: @elon_agi",
                        chat_id, message_id
                    )
                except Exception as e:
                    logger.error(f"❌ Stats edit failed: {e}")
                    
            elif call_data.startswith("add_photo_"):
                user_target = int(call_data.split("_")[2])
                if user_target == user_id and user_id in user_ads:
                    try:
                        markup = types.InlineKeyboardMarkup()
                        markup.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data=f"cancel_upload_{user_id}"))
                        
                        bot.edit_message_text(
                            "📸 Rasm yuklash\n\nMahsulot rasmlarini yuboring (2 tagacha)\n\n📱 Rasmdan keyin tugma paydo bo'ladi",
                            chat_id, message_id,
                            reply_markup=markup
                        )
                        # Set user state for photo upload
                        user_states[user_id] = "uploading_photos"
                    except Exception as e:
                        logger.error(f"❌ Add photo edit failed: {e}")
                        
            elif call_data.startswith("publish_now_"):
                user_target = int(call_data.split("_")[2])
                if user_target == user_id and user_id in user_ads:
                    try:
                        ad_data = user_ads[user_id]
                        # Publish without photos
                        published = publish_ad_to_channel(ad_data['text'], ad_data['photos'])
                        if published:
                            bot.edit_message_text(
                                f"✅ E'lon muvaffaqiyatli yuborildi!\n\n📂 Kategoriya: {ad_data['category']}\n🧠 AGI tomonidan takomillashtirilgan\n📢 Kanal: @elon_agi",
                                chat_id, message_id
                            )
                            # Clean up
                            del user_ads[user_id]
                        else:
                            bot.edit_message_text(
                                "❌ Kanalga yuborishda xatolik!\n\nBot @elon_agi kanalida admin bo'lishi kerak.",
                                chat_id, message_id
                            )
                    except Exception as e:
                        logger.error(f"❌ Publish now failed: {e}")
                        
            elif call_data.startswith("finish_upload_"):
                user_target = int(call_data.split("_")[2])
                if user_target == user_id and user_id in user_ads:
                    try:
                        ad_data = user_ads[user_id]
                        # Publish with photos
                        published = publish_ad_to_channel(ad_data['text'], ad_data['photos'])
                        if published:
                            photo_count = len(ad_data['photos'])
                            bot.edit_message_text(
                                f"✅ E'lon {photo_count} ta rasm bilan muvaffaqiyatli yuborildi!\n\n📂 Kategoriya: {ad_data['category']}\n📢 Kanal: @elon_agi",
                                chat_id, message_id
                            )
                        else:
                            bot.edit_message_text(
                                "❌ Kanalga yuborishda xatolik!",
                                chat_id, message_id
                            )
                        
                        # Clean up
                        del user_ads[user_id]
                        if user_id in user_states:
                            del user_states[user_id]
                    except Exception as e:
                        logger.error(f"❌ Finish upload failed: {e}")
                        
            elif call_data.startswith("cancel_upload_"):
                user_target = int(call_data.split("_")[2])
                if user_target == user_id and user_id in user_ads:
                    try:
                        # Clean up and return to main menu
                        del user_ads[user_id]
                        if user_id in user_states:
                            del user_states[user_id]
                        
                        bot.edit_message_text(
                            "❌ Rasm yuklash bekor qilindi.\n\n🔄 Yangi e'lon uchun /start bosing",
                            chat_id, message_id
                        )
                    except Exception as e:
                        logger.error(f"❌ Cancel upload failed: {e}")
                        
            elif call_data.startswith("continue_upload_"):
                user_target = int(call_data.split("_")[2])
                if user_target == user_id and user_id in user_ads:
                    # User wants to continue uploading - just acknowledge
                    logger.info(f"📸 User {user_id} continues photo upload")
        # Handle messages
        elif update.message:
            message = update.message
            user_id = message.from_user.id
            
            # Security check for all messages
            security_check = security_manager.check_user_security(user_id, message.text or "")
            if not security_check['allowed']:
                bot.reply_to(message, security_check['reason'])
                return "OK", 200
            
            # Handle photo uploads
            if message.photo and user_id in user_states and user_states[user_id] == "uploading_photos":
                if user_id in user_ads:
                    if len(user_ads[user_id]['photos']) < 2:
                        # Get the largest photo
                        photo = message.photo[-1]
                        user_ads[user_id]['photos'].append(photo.file_id)
                        
                        remaining = 2 - len(user_ads[user_id]['photos'])
                        
                        # Create buttons for easy completion
                        markup = types.InlineKeyboardMarkup()
                        markup.add(types.InlineKeyboardButton("✅ Tugadi - Yuborish", callback_data=f"finish_upload_{user_id}"))
                        if remaining > 0:
                            markup.add(types.InlineKeyboardButton("📸 Yana rasm qo'shish", callback_data=f"continue_upload_{user_id}"))
                        
                        if remaining > 0:
                            bot.reply_to(message, f"✅ Rasm qabul qilindi! Yana {remaining} ta rasm qo'shishingiz mumkin.", reply_markup=markup)
                        else:
                            bot.reply_to(message, "✅ 2 ta rasm yuklandi! Yangisini yuklang yoki tugating.", reply_markup=markup)
                    else:
                        # Replace last photo
                        photo = message.photo[-1]
                        user_ads[user_id]['photos'][-1] = photo.file_id
                        
                        markup = types.InlineKeyboardMarkup()
                        markup.add(types.InlineKeyboardButton("✅ Tugadi - Yuborish", callback_data=f"finish_upload_{user_id}"))
                        
                        bot.reply_to(message, "✅ Ohirgi rasm almashtirildi!", reply_markup=markup)
                return "OK", 200
            
            if message.text and message.text.startswith('/start'):
                logger.info(f"👋 Start command from user {user_id}")
                
                if user_id in user_agreements:
                    send_main_menu(message.chat.id)
                else:
                    send_agreement(message.chat.id)
                    
            elif message.text and user_id in user_agreements:
                text = message.text.strip()
                
                # Handle "Tugadi" command for photo upload completion (backup method)
                if text.lower() in ['tugadi', 'tugadi!', 'done'] and user_id in user_states and user_states[user_id] == "uploading_photos":
                    if user_id in user_ads:
                        ad_data = user_ads[user_id]
                        # Publish with photos
                        published = publish_ad_to_channel(ad_data['text'], ad_data['photos'])
                        if published:
                            photo_count = len(ad_data['photos'])
                            bot.reply_to(message, f"✅ E'lon {photo_count} ta rasm bilan muvaffaqiyatli yuborildi!\n\n📂 Kategoriya: {ad_data['category']}\n📢 Kanal: @elon_agi")
                        else:
                            bot.reply_to(message, "❌ Kanalga yuborishda xatolik!")
                        
                        # Clean up
                        del user_ads[user_id]
                        del user_states[user_id]
                    return "OK", 200
                
                if len(text) < 10:
                    bot.reply_to(message, "❌ E'lon juda qisqa! Kamida 10 ta belgi yozing.")
                    return jsonify({"status": "ok"})
                
                # Process ad with AGI
                processing_msg = bot.reply_to(message, "⏳ AGI e'lonni tahlil qilmoqda...")
                
                try:
                    # AGI processing
                    agi_result = process_ad_with_agi(text)
                    
                    if not agi_result['valid']:
                        # Handle validation errors
                        if agi_result['type'] == 'forbidden':
                            bot.edit_message_text(
                                f"{agi_result['reason']}\n\nIltimos, qoidalarga mos e'lon yuboring.",
                                processing_msg.chat.id, processing_msg.message_id
                            )
                            return "OK", 200
                        elif agi_result['type'] == 'incomplete' or agi_result['type'] == 'spam' or agi_result['type'] == 'virus':
                            suggestions_text = "\n".join([f"• {s}" for s in agi_result['suggestions']])
                            bot.edit_message_text(
                                f"❌ {agi_result['reason']}\n\nQo'shish kerak:\n{suggestions_text}\n\nTo'ldirilgan e'lonni qayta yuboring.",
                                processing_msg.chat.id, processing_msg.message_id
                            )
                            return "OK", 200
                    
                    formatted_ad = agi_result['formatted']
                    category = agi_result['category']
                    
                    # Store ad data temporarily and ask for photos
                    user_ads[user_id] = {
                        'text': formatted_ad,
                        'category': category,
                        'photos': []
                    }
                    
                    # Ask if user wants to add photos
                    markup = types.InlineKeyboardMarkup()
                    markup.add(types.InlineKeyboardButton("📸 Rasm qo'shish", callback_data=f"add_photo_{user_id}"))
                    markup.add(types.InlineKeyboardButton("📤 Rasmiz yuborish", callback_data=f"publish_now_{user_id}"))
                    
                    bot.edit_message_text(
                        f"✅ E'lon tayyorlandi!\n\n📂 Kategoriya: {category}\n\n📸 Mahsulot rasmlari qo'shasizmi?\n(2 tagacha rasm yuklash mumkin)",
                        processing_msg.chat.id, processing_msg.message_id,
                        reply_markup=markup
                    )
                    
                except Exception as e:
                    logger.error(f"AGI processing error: {e}")
                    bot.edit_message_text(
                        f"❌ E'lonni qayta ishlashda xatolik!\n\nXato: {str(e)}",
                        processing_msg.chat.id, processing_msg.message_id
                    )
            
            elif message.text and user_id not in user_agreements:
                bot.reply_to(message, "❌ Avval /start buyrug'i orqali shartlarni qabul qiling!")
            
            # Handle non-text messages (photos, documents, etc.)
            elif not message.text and user_id not in user_agreements:
                bot.reply_to(message, "❌ Avval /start buyrug'i orqali shartlarni qabul qiling!")
        
        return jsonify({"status": "ok"})
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({"status": "error", "message": str(e)})

@app.route('/health')
def health():
    """Health check"""
    return jsonify({"status": "healthy", "bot": "elon_agi"})

@app.route('/')
def index():
    """Index page"""
    return """
    <h1>E'lon AGI Bot - Webhook Mode</h1>
    <p>Bot status: Active</p>
    <p>Webhook URL: %s</p>
    <p>Health: <a href="/health">/health</a></p>
    """ % request.url_root

def setup_webhook():
    """Setup webhook with callback query support"""
    try:
        webhook_url = f"{WEBHOOK_URL}/{BOT_TOKEN}"
        
        # Remove old webhook
        bot.remove_webhook()
        logger.info("Old webhook removed")
        
        # Set webhook with allowed_updates including callback_query
        result = bot.set_webhook(
            url=webhook_url,
            allowed_updates=["message", "callback_query"]
        )
        
        if result:
            logger.info(f"✅ Webhook set with callback support: {webhook_url}")
        else:
            logger.error("❌ Webhook setup failed")
            
        # Verify webhook info
        webhook_info = bot.get_webhook_info()
        logger.info(f"📋 Webhook info: URL={webhook_info.url}, Updates={webhook_info.allowed_updates}")
            
        # Test bot
        bot_info = bot.get_me()
        logger.info(f"✅ Bot active: @{bot_info.username}")
        
    except Exception as e:
        logger.error(f"Webhook setup error: {e}")

if __name__ == "__main__":
    logger.info("🚀 E'lon AGI Bot - Webhook Mode")
    logger.info(f"📺 Kanal: @elon_agi")
    
    setup_webhook()
    
    port = int(os.environ.get("PORT", 5000))
    logger.info(f"🌐 Starting server on port {port}")
    
    app.run(host="0.0.0.0", port=port, debug=False)