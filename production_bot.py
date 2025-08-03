#!/usr/bin/env python3
"""
E'lon AGI Bot - Production Ready Version
Rasm yuklash funksiyasi bilan to'liq ishlaydi
"""

import os
import logging
import traceback
import time
from datetime import datetime
import re
import telebot
from telebot import types
import threading

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_bot_config():
    """Bot konfiguratsiyasini olish"""
    bot_token = os.getenv("BOT_TOKEN")
    channel_id = os.getenv("CHANNEL_ID")
    
    if not bot_token:
        try:
            from dotenv import load_dotenv
            load_dotenv()
            bot_token = os.getenv("BOT_TOKEN")
            channel_id = os.getenv("CHANNEL_ID")
        except ImportError:
            pass
    
    try:
        from settings import BOT_TOKEN as settings_token, CHANNEL_ID as settings_channel
        if not bot_token:
            bot_token = settings_token
        if not channel_id:
            channel_id = settings_channel
    except ImportError:
        pass
    
    if not bot_token:
        print("🤖 Bot Token kerak!")
        bot_token = input("Bot Token kiriting: ").strip()
        if not bot_token:
            print("❌ Bot Token kiritilmadi!")
            exit(1)
    
    if not channel_id:
        channel_id = "-1002607568935"  # E'lon AGI kanal ID
    
    return bot_token, channel_id

# Konfiguratsiyani olish
BOT_TOKEN, CHANNEL_ID = get_bot_config()

if CHANNEL_ID == "https://t.me/elon_agi" or CHANNEL_ID == "@elon_agi":
    CHANNEL_ID = "-1002607568935"

print(f"✅ Bot Token: {BOT_TOKEN[:10]}...")
print(f"✅ Kanal: {CHANNEL_ID}")

# AGI modullarini import qilish
AGI_AVAILABLE = False
try:
    from agi_core.tahrir import agi_format_text, detect_category, clean_and_enhance_text
    from agi_core.filters import is_allowed, get_content_score
    from agi_core.profil import get_user_profile, update_user_trust, create_user_profile
    from agi_core.intelligent_collector import analyze_ad_completeness, create_completion_prompt
    AGI_AVAILABLE = True
    print("✅ AGI modullari muvaffaqiyatli yuklandi")
except ImportError as e:
    print(f"❌ AGI import xatosi: {e}")
    print("⚠️ Basic mode da ishlaydi")
    AGI_AVAILABLE = False

# AGI fallback functions
if not AGI_AVAILABLE:
    def get_user_profile(user_id):
        return {"user_id": user_id, "trust_score": 50}
    
    def create_user_profile(user_id, username, first_name):
        return {"user_id": user_id, "trust_score": 50}
    
    def update_user_trust(user_id, change, reason):
        pass
    
    def is_allowed(text):
        blocked = ['spam', 'porn', 'narkotik', 'qurol']
        text_lower = text.lower()
        for word in blocked:
            if word in text_lower:
                return {"allowed": False, "reason": f"Ruxsat etilmagan so'z: {word}", "found_words": [word]}
        return {"allowed": True, "reason": "", "found_words": []}
    
    def analyze_ad_completeness(text, category):
        text_lower = text.lower()
        missing_info = []
        
        has_phone = ('+998' in text or 'tel' in text_lower or 'telefon' in text_lower or 
                    re.search(r'\d{2,3}[-\s]?\d{3}[-\s]?\d{2}[-\s]?\d{2}', text))
        if not has_phone:
            missing_info.append({
                "type": "telefon",
                "question": "Telefon raqamingizni kiriting",
                "suggestion": "Masalan: +998901234567"
            })
        
        has_price = (any(word in text_lower for word in ['som', '$', 'dollar', 'ming', 'million', 'kelishiladi', 'tekin', 'bepul']) or
                    re.search(r'\d+[\s]*(som|ming|dollar|\$)', text_lower) or
                    re.search(r'\b\d{3,}\b', text))
        if not has_price:
            missing_info.append({
                "type": "narx", 
                "question": "Narxni ko'rsating",
                "suggestion": "Aniq narx yoki 'kelishiladi' deb yozing"
            })
        
        is_complete = len(missing_info) == 0
        completeness_score = max(30, 100 - (len(missing_info) * 25))
        
        return {
            "is_complete": is_complete,
            "missing_info": missing_info,
            "completeness_score": completeness_score,
            "quality_rating": "Yaxshi" if is_complete else "O'rtacha"
        }
    
    def detect_category(text):
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['mashina', 'avtomobil', 'mator', 'toyota', 'chevrolet', 'nexia', 'matiz']):
            return "avtomobil"
        if any(word in text_lower for word in ['telefon', 'iphone', 'samsung', 'xiaomi', 'redmi', 'oppo', 'vivo']):
            return "telefon"
        if any(word in text_lower for word in ['uy', 'hovli', 'kvartira', 'xona', 'ijara', 'sotuv', 'yer']):
            return "uy-joy"
        if any(word in text_lower for word in ['kiyim', 'ko\'ylak', 'shim', 'oyoq kiyim']):
            return "kiyim"
        if any(word in text_lower for word in ['stol', 'stul', 'divan', 'krovat', 'shkaf', 'mebel']):
            return "mebel"
        if any(word in text_lower for word in ['ish', 'ishchi', 'vakansiya', 'maosh']):
            return "ish"
        if any(word in text_lower for word in ['xizmat', 'ta\'mir', 'tikish', 'yuvish']):
            return "xizmat"
        return "umumiy"
    
    def agi_format_text(text, category, user_profile=None):
        emojis = {
            "avtomobil": "🚗", "telefon": "📱", "uy-joy": "🏠",
            "kiyim": "👕", "mebel": "🪑", "ish": "💼", 
            "xizmat": "🔧", "umumiy": "📦"
        }
        
        emoji = emojis.get(category, "📦")
        category_uz = {
            "avtomobil": "AVTOMOBIL", "telefon": "TELEFON", "uy-joy": "UY-JOY", 
            "kiyim": "KIYIM", "mebel": "MEBEL", "ish": "ISH",
            "xizmat": "XIZMAT", "umumiy": "E'LON"
        }.get(category, "E'LON")
        
        return f"""{emoji} {category_uz}
━━━━━━━━━━━━━━━━━━━━

📝 Tavsif:
{text}

━━━━━━━━━━━━━━━━━━━━
📅 Sana: {datetime.now().strftime('%d.%m.%Y')}
🏷️ #{category} #elonagi

💬 Bot orqali: @ElonAGI_bot"""

# Bot yaratish
bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)

# GLOBAL USER STATES 
user_states = {}
user_data = {}
user_photos = {}

def reset_user_session(user_id):
    """Foydalanuvchi sessiyasini tozalash"""
    user_states.pop(user_id, None)
    user_data.pop(user_id, None)
    user_photos.pop(user_id, None)

# CALLBACK HANDLERS - Rasmlar uchun
@bot.callback_query_handler(func=lambda call: call.data in ["add_photos", "publish_now"])
def handle_photo_callback(call):
    """Rasm qo'shish yoki darhol chiqarish tugmalari"""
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
            
            # HTML taglarni olib tashlab kanalga yuborish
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
            
            if AGI_AVAILABLE:
                update_user_trust(user_id, +3, "quick_publish")
                
        except Exception as e:
            error_msg = f"""❌ Kanalga yuborishda xato
            
🔧 Xato: {str(e)}
📞 Yordam: @elon_agi"""
            
            bot.edit_message_text(
                error_msg,
                call.message.chat.id,
                call.message.message_id
            )

# RASM HANDLER
@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    """Rasmlarni qabul qilish va saqlash"""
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
        if current_count == 1:
            markup.row(
                types.InlineKeyboardButton("📷 +1 Rasm", callback_data="waiting_more"),
                types.InlineKeyboardButton("🚀 Chiqarish", callback_data="publish_with_photos")
            )
        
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

# RASMLAR BILAN CHIQARISH CALLBACK
@bot.callback_query_handler(func=lambda call: call.data == "publish_with_photos")
def publish_with_photos(call):
    """Rasmlar bilan e'lonni chiqarish"""
    user_id = call.from_user.id
    
    try:
        user_ad_data = user_data.get(user_id, {})
        user_imgs = user_photos.get(user_id, [])
        formatted_text = user_ad_data.get('formatted_text', '')
        
        if not user_imgs:
            bot.answer_callback_query(call.id, "❌ Rasmlar topilmadi!")
            return
            
        if len(user_imgs) == 1:
            # HTML taglarni olib tashlab kanalga yuborish
            clean_text = formatted_text.replace('<b>', '').replace('</b>', '')
            channel_message = bot.send_photo(
                CHANNEL_ID,
                user_imgs[0]['file_id'],
                caption=clean_text
            )
        else:
            media = []
            # HTML taglarni olib tashlab kanalga yuborish
            clean_text = formatted_text.replace('<b>', '').replace('</b>', '')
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
        
        if AGI_AVAILABLE:
            update_user_trust(user_id, +5, f"photo_publish_{len(user_imgs)}_images")
            
    except Exception as e:
        error_msg = f"""❌ Rasmlar bilan chiqarishda xato
        
🔧 Xato: {str(e)}
📞 Yordam: @elon_agi"""
        
        bot.edit_message_text(
            error_msg,
            call.message.chat.id,
            call.message.message_id
        )

# GLOBAL USER AGREEMENT STATE
user_agreements = {}

# START COMMAND
@bot.message_handler(commands=['start'])
def start_command(message):
    """Start command handler with mandatory agreement"""
    user_id = message.from_user.id
    username = message.from_user.username or ""
    first_name = message.from_user.first_name or ""
    
    # Shartnoma tekshirish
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
    
    # User profile creation
    if AGI_AVAILABLE:
        user_profile = get_user_profile(user_id)
        if not user_profile:
            create_user_profile(user_id, username, first_name)
            user_profile = get_user_profile(user_id)
    
    start_text = """🚀 E'lon AGI Botga Xush Kelibsiz!
━━━━━━━━━━━━━━━━━━━━

🧠 AGI qobiliyatlari:
• Aqlli matn tahrirlash
• Avtomatik kategoriya aniqlash
• Professional formatlash
• Rasm qo'shish (2 tagacha)

📝 Qanday ishlaydi:
1. E'lon matnini yuboring
2. AGI tahlil qiladi
3. Rasm qo'shing (ixtiyoriy)
4. Kanalga professional chiqariladi

🎯 Tayyor? E'lon matnini yuboring!"""
    
    markup = types.InlineKeyboardMarkup()
    markup.row(types.InlineKeyboardButton("📝 E'lon berish", callback_data="create_ad"))
    
    bot.send_message(message.chat.id, start_text, reply_markup=markup)

# TERMS CALLBACK HANDLERS
@bot.callback_query_handler(func=lambda call: call.data in ["accept_terms", "reject_terms"])
def handle_terms(call):
    """Shartnoma qabul qilish/rad etish"""
    user_id = call.from_user.id
    
    if call.data == "accept_terms":
        user_agreements[user_id] = True
        
        welcome_text = """✅ SHARTNOMA QABUL QILINDI!
━━━━━━━━━━━━━━━━━━━━

🚀 E'lon AGI Botga Xush Kelibsiz!

🧠 AGI qobiliyatlari:
• Aqlli matn tahrirlash
• Avtomatik kategoriya aniqlash
• Professional formatlash
• Rasm qo'shish (2 tagacha)

📝 Qanday ishlaydi:
1. E'lon matnini yuboring
2. AGI tahlil qiladi
3. Rasm qo'shing (ixtiyoriy)
4. Kanalga professional chiqariladi

🎯 Tayyor? E'lon matnini yuboring!"""
        
        markup = types.InlineKeyboardMarkup()
        markup.row(types.InlineKeyboardButton("📝 E'lon berish", callback_data="create_ad"))
        
        bot.edit_message_text(
            welcome_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
        
        # User profile creation
        if AGI_AVAILABLE:
            username = call.from_user.username or ""
            first_name = call.from_user.first_name or ""
            user_profile = get_user_profile(user_id)
            if not user_profile:
                create_user_profile(user_id, username, first_name)
        
        logger.info(f"User {user_id} accepted terms")
        
    elif call.data == "reject_terms":
        reject_text = """❌ SHARTNOMA RAD ETILDI
━━━━━━━━━━━━━━━━━━━━

🚫 Bot xizmatlaridan foydalana olmaysiz.

📞 Savollar uchun: @elon_agi

Agar fikringizni o'zgartirsangiz, /start buyrug'ini qaytadan yuboring."""
        
        bot.edit_message_text(
            reject_text,
            call.message.chat.id,
            call.message.message_id
        )
        
        logger.info(f"User {user_id} rejected terms")

# CALLBACK HANDLER
@bot.callback_query_handler(func=lambda call: call.data == "create_ad")
def create_ad_callback(call):
    """E'lon yaratish callback"""
    user_id = call.from_user.id
    
    # Shartnoma tekshirish
    if user_id not in user_agreements:
        bot.answer_callback_query(call.id, "⚠️ Avval shartlarni qabul qiling!")
        return
        
    create_message = """📝 E'lon yaratish

🧠 AGI qanday yordam beradi:
• Matnni chuqur tahlil qiladi
• Imlo va grammatikani tuzatadi
• Etishmayotgan ma'lumotni so'raydi
• Professional formatga keltiradi
• To'g'ri kategoriyaga ajratadi

📸 RASM YUKLASH (2 tagacha):
• Avval e'lon matnini yuboring
• Keyin rasmlar yuklaysiz
• Maximum 2 ta rasm qo'shish mumkin

💬 Endi e'lon matnini yuboring!
Masalan: "iPhone 13 sotaman, yaxshi holatda, 128GB xotira"

🎯 Maslahat: To'liq ma'lumot va rasmlar bilan e'loningiz yanada samarali bo'ladi!"""

    bot.edit_message_text(
        create_message,
        call.message.chat.id, 
        call.message.message_id
    )

# MESSAGE HANDLER
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """Barcha xabarlarni qabul qilish"""
    if message.content_type != 'text':
        return
        
    user_id = message.from_user.id
    username = message.from_user.username or ""
    text = message.text.strip()
    
    # Shartnoma tekshirish
    if user_id not in user_agreements:
        bot.reply_to(message, "⚠️ Avval /start buyrug'ini yuboring va shartlarni qabul qiling!")
        return
    
    if not text:
        bot.reply_to(message, "❌ Bo'sh xabar. Iltimos, e'lon matnini yuboring.")
        return
    
    processing_msg = bot.reply_to(message, "🧠 AGI tahlil qilmoqda...")
    
    try:
        # User profile
        user_profile = None
        if AGI_AVAILABLE:
            user_profile = get_user_profile(user_id)
            if not user_profile:
                create_user_profile(user_id, username, message.from_user.first_name or "")
                user_profile = get_user_profile(user_id)
        
        # Content filter
        content_check = is_allowed(text)
        if not content_check['allowed']:
            violation_msg = f"""🚫 AGI XAVFSIZLIK TIZIMI
━━━━━━━━━━━━━━━━━━━━

❌ E'LON RAD ETILDI

📋 Sabab: {content_check['reason']}
🔍 Aniqlangan: {', '.join(content_check['found_words']) if content_check['found_words'] else 'Taqiqlangan kontent'}

⚠️ OGOHLANTIRISH:
Bu turdagi kontent bizning kanalimizda taqiqlangan.

📞 Qo'llab-quvvatlash: @elon_agi"""

            bot.edit_message_text(
                violation_msg,
                processing_msg.chat.id,
                processing_msg.message_id
            )
            
            if AGI_AVAILABLE:
                update_user_trust(user_id, -10, f"content_violation: {content_check['reason']}")
            
            logger.warning(f"CONTENT VIOLATION - User {user_id} (@{username}): {content_check['reason']}")
            return
        
        # Category detection
        category = detect_category(text)
        
        # Completeness analysis
        completeness_analysis = analyze_ad_completeness(text, category)
        
        # Agar ma'lumot to'liq bo'lmasa
        if not completeness_analysis['is_complete'] and completeness_analysis['missing_info']:
            missing_info = completeness_analysis['missing_info'][0]
            
            question_text = f"""🤔 AGI chuqur tahlil natijasi:

📂 Kategoriya: {category}
📊 To'liqlik: {completeness_analysis['completeness_score']}%

❓ Etishmayotgan ma'lumot:
{missing_info['question']}

💡 Taklif: {missing_info['suggestion']}

📝 Iltimos, javob yuboring:"""
            
            bot.edit_message_text(
                question_text,
                processing_msg.chat.id,
                processing_msg.message_id
            )
            return
        
        # To'liq ma'lumot bor - rasm so'rash
        user_states[user_id] = "waiting_for_photos"
        user_data[user_id] = {
            'text': text,
            'category': category,
            'user_profile': user_profile,
            'formatted_text': agi_format_text(text, category, user_profile)
        }
        user_photos[user_id] = []
        
        photo_request_msg = f"""📸 E'LONINGIZ TAYYOR!
━━━━━━━━━━━━━━━━━━━━

✅ Tahlil yakunlandi:
🎯 Kategoriya: {category}  
📊 To'liqlik: {completeness_analysis['completeness_score']}%
⭐ Sifat: {completeness_analysis['quality_rating']}

📷 RASM QO'SHISH (ixtiyoriy):
• Maximum 2 ta rasm yuklang
• Yuqori sifatli rasmlar tanlang
• Rasmlar e'lonni yanada jozibali qiladi

🎯 2 xil tanlov:"""
        
        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton("📷 Rasm qo'shish", callback_data="add_photos"),
            types.InlineKeyboardButton("🚀 Darhol chiqarish", callback_data="publish_now")
        )
        
        bot.edit_message_text(
            photo_request_msg,
            processing_msg.chat.id,
            processing_msg.message_id,
            reply_markup=markup
        )
        
    except Exception as e:
        logger.error(f"AGI xatolik: {str(e)}")
        bot.edit_message_text(
            "❌ AGI xatolik. Qaytadan urinib ko'ring.",
            processing_msg.chat.id,
            processing_msg.message_id
        )

def main():
    """Asosiy ishga tushirish funksiyasi"""
    logger.info("🚀 E'lon AGI Production Bot ishga tushmoqda...")
    logger.info(f"📺 Kanal: {CHANNEL_ID}")
    logger.info(f"🧠 AGI Status: {'Faol' if AGI_AVAILABLE else 'Basic Mode'}")
    
    try:
        # Kanal mavjudligini tekshirish
        try:
            channel_info = bot.get_chat(CHANNEL_ID)
            logger.info(f"✅ Kanal topildi: {channel_info.title}")
        except Exception as e:
            logger.warning(f"⚠️ Kanal tekshirishda xato: {e}")
            logger.info("🔄 Kanal ID bilan davom etamiz...")
        
        logger.info("🤖 Bot uzluksiz rejimda ishga tushmoqda...")
        
        # Polling boshlanishi
        attempt = 1
        while True:
            try:
                logger.info(f"🔄 Polling boshlandi (urinish #{attempt})")
                bot.infinity_polling(
                    timeout=10,
                    long_polling_timeout=10,
                    none_stop=True,
                    allowed_updates=['message', 'callback_query']
                )
                
            except Exception as polling_error:
                logger.error(f"❌ Polling xatosi #{attempt}: {polling_error}")
                
                if "409" in str(polling_error):
                    logger.info("⏳ 409 conflict - 30 soniya kutamiz...")
                    time.sleep(30)
                else:
                    wait_time = min(3 * attempt, 30)
                    logger.info(f"⏳ {wait_time} soniya kutib qayta urinish...")
                    time.sleep(wait_time)
                
                attempt += 1
                if attempt > 50:
                    logger.error("❌ 50 urinishdan keyin to'xtatildi")
                    break
                    
    except KeyboardInterrupt:
        logger.info("🛑 Bot to'xtatildi (Ctrl+C)")
    except Exception as e:
        logger.error(f"❌ Kritik xato: {e}")
        logger.error(traceback.format_exc())

if __name__ == "__main__":
    main()