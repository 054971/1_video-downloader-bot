import telebot
import requests

BOT_TOKEN = "8299021609:AAFUqShx6WcWGd-Z25dd1P_CRcv0HwL0xBU"
bot = telebot.TeleBot(BOT_TOKEN)

# رسالة البدء
@bot.message_handler(commands=['start'])
def start_message(message):
    bot.reply_to(message, "أرسل رابط الفيديو من التيك توك أو الانستقرام وسأحمّله لك بدون علامة مائية.")

# تنزيل فيديو
@bot.message_handler(func=lambda m: True)
def download_video(message):
    url = message.text.strip()

    # API مجانية للتنزيل
    api = f"https://api.giftedapis.com/api/download?url={url}"

    try:
        r = requests.get(api).json()
        video = r["result"]["video"]

        bot.send_message(message.chat.id, "• جاري تحميل الفيديو، انتظر قليلًا...")
        bot.send_video(message.chat.id, video)

    except:
        bot.send_message(message.chat.id, "❌ رابط غير صالح أو حدث خطأ. جرّب رابط آخر.")

bot.polling() 