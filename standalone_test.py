
import os
import telebot
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ")

try:
    bot = telebot.TeleBot(BOT_TOKEN)
    bot_info = bot.get_me()
    logger.info(f"✅ Standalone bot test successful: @{bot_info.username}")
    print("STANDALONE_TEST_SUCCESS")
except Exception as e:
    logger.error(f"❌ Standalone test failed: {e}")
    print("STANDALONE_TEST_FAILED")
