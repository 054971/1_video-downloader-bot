import telebot
import requests

BOT_TOKEN = "8299021609:AAFUqShx6WcWGd-Z25dd1P_CRcv0HwL0xBU"
bot = telebot.TeleBot(BOT_TOKEN)

# تفكيك روابط tiktok القصيرة vm.tiktok.com
def expand_tiktok_link(url):
    try:
        r = requests.get(url, allow_redirects=True)
        return r.url
    except:
        return url

# رسالة البدء
@bot.message_handler(commands=['start'])
def start_message(message):
    bot.reply_to(message, "أرسل رابط الفيديو من TikTok أو Instagram 📥✨")

# استقبال الرابط
@bot.message_handler(func=lambda m: True)
def download_video(message):
    url = message.text.strip()

    # لو الرابط قصير → نفكّه
    if "vm.tiktok.com" in url:
        url = expand_tiktok_link(url)

    api = f"https://api.giftedapis.com/api/download?url={url}"

    bot.send_message(message.chat.id, "⏳ جاري جلب الفيديو...")

    try:
        r = requests.get(api).json()
        video = r["result"]["video"]
        bot.send_video(message.chat.id, video)

    except Exception as e:
        bot.send_message(message.chat.id, "❌ الرابط غير صالح أو حدث خطأ.\nجرّب رابط آخر.")

bot.polling() 