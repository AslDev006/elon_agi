"""
E'lon AGI Bot - Asosiy fayl
AGI asosida ishlovchi e'lon joylashtirish tizimi
"""
import telebot
import logging
import traceback
from datetime import datetime

from settings import BOT_TOKEN, CHANNEL_ID
try:
    from agi_core.tahrir import agi_format_text, detect_category
    from agi_core.filters import is_allowed, get_content_score
    from agi_core.profil import get_user_profile, update_user_trust
    AGI_AVAILABLE = True
except ImportError as e:
    print(f"AGI import error: {e}")
    AGI_AVAILABLE = False
    
    # Fallback functions
    def agi_format_text(text, category="umumiy", user_profile=None):
        return f"📦 E'LON\n\n{text}\n\n📅 Sana: {datetime.now().strftime('%d.%m.%Y')}"
    
    def detect_category(text):
        return "umumiy"
    
    def is_allowed(text):
        return {"allowed": True, "reason": "", "found_words": []}
    
    def get_content_score(text):
        return 75
    
    def get_user_profile(user_id):
        return {"user_id": user_id, "trust_score": 50}
    
    def update_user_trust(user_id, change, reason):
        return True
try:
    from database.supabase_client import supabase_client
    from database.models import save_ad, save_user, get_user_stats
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"Database import error: {e}")
    DATABASE_AVAILABLE = False
    
    # Fallback functions
    def save_user(user_id, username="", first_name=""):
        return {"user_id": user_id, "trust_score": 50}
    
    def save_ad(*args, **kwargs):
        return True
    
    def get_user_stats(user_id):
        return {"trust_score": 50, "total_ads": 0, "approved_ads": 0, "rejected_ads": 0}
try:
    from utils.helpers import escape_markdown, generate_ad_id
    from utils.validators import validate_text_length
    UTILS_AVAILABLE = True
except ImportError as e:
    print(f"Utils import error: {e}")
    UTILS_AVAILABLE = False
    
    # Fallback functions
    def escape_markdown(text):
        return text
    
    def generate_ad_id():
        return f"AD{int(datetime.now().timestamp())}"
    
    def validate_text_length(text):
        return 10 <= len(text.strip()) <= 2000

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Bot obyektini yaratish
bot = telebot.TeleBot(BOT_TOKEN)

# Foydalanuvchi holatlarini saqlash uchun
user_states = {}

@bot.message_handler(commands=['start'])
def start_command(message):
    """Bot boshlang'ich buyrug'i"""
    try:
        user_id = message.from_user.id
        username = message.from_user.username or "No username"
        first_name = message.from_user.first_name or "User"
        
        # Foydalanuvchini bazaga saqlash
        save_user(user_id, username, first_name)
        
        welcome_message = f"""
🤖 Assalomu alaykum, {first_name}!

Men E'lon AGI botiman. Sizning e'lonlaringizni AGI yordamida avtomatik tahrirlayman va kanalga chiqaraman.

📝 **Qanday ishlaydi:**
1. E'lon matnini yozing
2. Men uni tahlil qilaman va tahririlayman
3. Agar mos bo'lsa, kanalga chiqaraman

⚠️ **Qoidalar:**
• Spam, siyosiy yoki diniy mazmun taqiqlanadi
• Minimal 10, maksimal 2000 belgi
• Faqat halol savdo-sotiq e'lonlari

💡 Endi e'loningizni yozing!
"""
        
        bot.reply_to(message, welcome_message)
        logger.info(f"Yangi foydalanuvchi: {user_id} - {username}")
        
    except Exception as e:
        logger.error(f"Start command error: {str(e)}")
        bot.reply_to(message, "❌ Xatolik yuz berdi. Iltimos qaytadan urinib ko'ring.")

@bot.message_handler(commands=['stats'])
def stats_command(message):
    """Foydalanuvchi statistikasini ko'rsatish"""
    try:
        user_id = message.from_user.id
        stats = get_user_stats(user_id)
        
        if not stats:
            bot.reply_to(message, "📊 Hozircha statistikangiz yo'q. Birinchi e'loningizni yuboring!")
            return
            
        stats_message = f"""
📊 **Sizning statistikangiz:**

👤 Ishonch reytingi: {stats.get('trust_score', 50)}/100
📝 Jami e'lonlar: {stats.get('total_ads', 0)}
✅ Tasdiqlangan: {stats.get('approved_ads', 0)}
❌ Rad etilgan: {stats.get('rejected_ads', 0)}
📅 Ro'yxatdan o'tgan: {stats.get('created_at', 'Nomalum')}
"""
        
        bot.reply_to(message, stats_message)
        
    except Exception as e:
        logger.error(f"Stats command error: {str(e)}")
        bot.reply_to(message, "❌ Statistikani yuklashda xatolik yuz berdi.")

@bot.message_handler(commands=['help'])
def help_command(message):
    """Yordam buyrug'i"""
    help_text = """
🆘 **Yordam bo'limi:**

**Asosiy buyruqlar:**
• /start - Botni qayta ishga tushirish
• /stats - Statistikangizni ko'rish
• /help - Bu yordam sahifasi

**E'lon qoidalari:**
• Matn uzunligi: 10-2000 belgi
• Taqiqlangan: spam, siyosat, diniy mazmun
• Faqat halol savdo-sotiq

**Misol e'lon:**
"iPhone 13 sotiladi. Holati a'lo, kafolat bor. Narxi: 8,000,000 so'm. Telefon: +998901234567"

**Yordam kerakmi?** @support_username ga murojaat qiling.
"""
    
    bot.reply_to(message, help_text)

@bot.message_handler(func=lambda message: True)
def handle_ad_text(message):
    """E'lon matnini qayta ishlash"""
    try:
        user_id = message.from_user.id
        
        # Rate limiting tekshirish
        if not check_rate_limit(user_id):
            bot.reply_to(message, "⏰ Juda tez yozyapsiz. 2 soniya kutib turing.")
            return
            
        user_text = message.text.strip()
        
        # Juda uzun xabarlar uchun tekshirish  
        if len(user_text) > 4000:
            bot.reply_to(message, "❌ Xabar juda uzun. 4000 belgidan kam bo'lishi kerak.")
            return
        
        # Matn uzunligini tekshirish
        if not validate_text_length(user_text):
            bot.reply_to(message, f"❌ Matn uzunligi 10-2000 belgi orasida bo'lishi kerak. Sizniki: {len(user_text)} belgi")
            return
            
        # Foydalanuvchi profilini olish
        user_profile = get_user_profile(user_id)
        if not user_profile:
            bot.reply_to(message, "❌ Profil topilmadi. /start buyrug'ini ishga tushiring.")
            return
            
        # Trust score tekshirish
        if user_profile.get('trust_score', 50) < 20:
            bot.reply_to(message, "❌ Sizning ishonch reytingingiz juda past. Moderator bilan bog'laning.")
            return
            
        # "Tahlil qilinmoqda" xabari
        processing_msg = bot.reply_to(message, "🧠 AGI tomonidan tahlil qilinmoqda...")
        
        # Content filterlash
        content_check = is_allowed(user_text)
        if not content_check['allowed']:
            bot.edit_message_text(
                f"❌ E'lon rad etildi:\n\n**Sabab:** {content_check['reason']}\n**Topilgan:** {', '.join(content_check['found_words'])}",
                processing_msg.chat.id,
                processing_msg.message_id
            )
            
            # Trust score kamaytirish
            update_user_trust(user_id, -5, "content_violation")
            
            # Moderatsiya logini saqlash
            save_moderation_log(user_id, user_text, "rejected", content_check['reason'])
            return
            
        # Kategoriyani aniqlash
        category = detect_category(user_text)
        
        # Matnni formatlash
        formatted_text = agi_format_text(user_text, category, user_profile)
        
        # Kanalga yuborish
        try:
            channel_message = bot.send_message(CHANNEL_ID, formatted_text)
            
            # Muvaffaqiyatli yuborildi
            bot.edit_message_text(
                f"✅ **E'lon muvaffaqiyatli chiqarildi!**\n\n📂 Kategoriya: {category}\n🔗 Kanal: {CHANNEL_ID}",
                processing_msg.chat.id,
                processing_msg.message_id
            )
            
            # Bazaga saqlash
            ad_id = generate_ad_id()
            save_ad(user_id, ad_id, user_text, formatted_text, category, "approved", channel_message.message_id)
            
            # Trust score oshirish
            update_user_trust(user_id, +2, "successful_post")
            
            logger.info(f"E'lon chiqarildi: User {user_id}, Category: {category}")
            
        except Exception as channel_error:
            logger.error(f"Kanalga yuborishda xatolik: {str(channel_error)}")
            bot.edit_message_text(
                "❌ Kanalga yuborishda xatolik yuz berdi. Admin bilan bog'laning.",
                processing_msg.chat.id,
                processing_msg.message_id
            )
            
            # Xatolikni bazaga saqlash
            save_moderation_log(user_id, user_text, "channel_error", str(channel_error))
            
    except Exception as e:
        logger.error(f"Handle ad error: {str(e)}\n{traceback.format_exc()}")
        bot.reply_to(message, "❌ Kutilmagan xatolik yuz berdi. Iltimos qaytadan urinib ko'ring.")

def save_moderation_log(user_id, text, status, reason):
    """Moderatsiya logini saqlash"""
    try:
        log_data = {
            "user_id": user_id,
            "text": text[:500],  # Birinchi 500 belgini saqlash
            "status": status,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
        
        supabase_client.table("moderation_log").insert(log_data).execute()
        
    except Exception as e:
        logger.error(f"Moderation log save error: {str(e)}")

# Rate limiting check function
def check_rate_limit(user_id):
    """Rate limiting tekshirish"""
    try:
        current_time = datetime.now()
        
        if user_id in user_states:
            last_message_time = user_states[user_id].get('last_message_time')
            if last_message_time and (current_time - last_message_time).seconds < 2:
                return False
                
        user_states[user_id] = user_states.get(user_id, {})
        user_states[user_id]['last_message_time'] = current_time
        return True
        
    except Exception as e:
        logger.error(f"Rate limit check error: {str(e)}")
        return True  # Xatolik bo'lsa ruxsat berish

if __name__ == "__main__":
    try:
        logger.info("E'lon AGI Bot ishga tushmoqda...")
        logger.info(f"Bot TOKEN: {'✓ Mavjud' if BOT_TOKEN != 'your_bot_token_here' else '✗ Yo`q'}")
        logger.info(f"Channel ID: {CHANNEL_ID}")
        
        # Supabase bog'lanishini tekshirish
        try:
            test_response = supabase_client.table("users").select("*").limit(1).execute()
            logger.info("Supabase bog'lanishi: ✓ Muvaffaqiyatli")
        except Exception as db_error:
            logger.warning(f"Supabase bog'lanishi: ✗ Xatolik - {str(db_error)}")
            
        # Botni ishga tushirish
        bot.infinity_polling(timeout=10, long_polling_timeout=5)
        
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi (Ctrl+C)")
    except Exception as e:
        logger.error(f"Bot ishga tushirishda xatolik: {str(e)}")
        logger.error(traceback.format_exc())
