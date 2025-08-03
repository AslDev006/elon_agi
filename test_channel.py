import telebot
from settings import BOT_TOKEN

CHANNEL_ID = -1002055798042
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['test'])
def test(msg):
    try:
        bot.send_message(CHANNEL_ID, "✅ Kanalga test xabar yuborilmoqda!")
        bot.reply_to(msg, "✅ Yuborildi!")
    except Exception as e:
        bot.reply_to(msg, f"❌ Kanalga yuborilmadi:\n\n{e}")

if __name__ == "__main__":
    bot.infinity_polling()