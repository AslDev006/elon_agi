"""
E'lon AGI Bot Settings
Maxfiy sozlamalar va konfiguratsiya
"""
import os

# Telegram Bot sozlamalari
BOT_TOKEN = os.getenv("BOT_TOKEN", "your_bot_token_here")
CHANNEL_ID = os.getenv("CHANNEL_ID", "-1002607568935")  # E'lon AGI kanal ID

# Supabase sozlamalari
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://your-project.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "your_supabase_anon_key")

# AGI sozlamalari
MAX_TEXT_LENGTH = 2000
MIN_TEXT_LENGTH = 10

# Content moderation sozlamalari
BLOCKED_WORDS = [
    "siyosat", "diniy", "spam", "porn", "reklama", "bot", "hack",
    "narkotik", "qurol", "terrorism", "extremism", "nafrat"
]

# Emoji katalogi
CATEGORY_EMOJIS = {
    "avtomobil": "🚗",
    "telefon": "📱",
    "uy-joy": "🏠",
    "kiyim": "👕",
    "elektronika": "💻",
    "mebel": "🪑",
    "sport": "⚽",
    "kitob": "📚",
    "ish": "💼",
    "xizmat": "🔧",
    "umumiy": "📦"
}

# Trust rating sozlamalari
INITIAL_TRUST_SCORE = 50
MAX_TRUST_SCORE = 100
MIN_TRUST_SCORE = 0

# Database table nomlari
USERS_TABLE = "users"
ADS_TABLE = "ads"
MODERATION_LOG_TABLE = "moderation_log"
