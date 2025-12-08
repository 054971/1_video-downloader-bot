import os
import telebot
import requests
from urllib.parse import quote_plus

# استخدم TOKEN من متغير البيئة
TOKEN = os.getenv("TOKEN") or os.getenv("BOT_TOKEN") or "8299021609:AAFUqShx6WcWGd-Z25dd1P_CRcv0HwL0xBU"
bot = telebot.TeleBot(TOKEN, parse_mode=None)

# دالة لتوسيع الرابط إذا كان مختصراً (يتبع إعادة التوجيه)
def expand_url(url, timeout=10):
    try:
        # نستخدم GET لأن بعض المواقع تحتاج GET ليعيد توجيه إلى الرابط الحقيقي
        r = requests.get(url, allow_redirects=True, timeout=timeout, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })
        return r.url  # هذا هو الرابط النهائي بعد كل الـ redirects
    except Exception as e:
        print("expand_url error:", e)
        return None

# دالة لتحميل الفيديو باستخدام API خارجي (مثل giftedapis أو أي API تعمل معه)
def get_video_url_from_api(final_url):
    try:
        # **إذا عندك API أفضل ضع هنا رابط ال API الخاص بك**
        # مثال يستخدم نفس API السابق (قد تحتاج استبداله إذا لا يعمل)
        api = f"https://api.giftedapis.com/api/download?url={quote_plus(final_url)}"
        r = requests.get(api, timeout=20)
        data = r.json()
        # توقع أن تكون البنية: {"result": {"video": "https://..."}}
        if isinstance(data, dict) and data.get("result") and data["result"].get("video"):
            return data["result"]["video"]
        print("API response:", data)
        return None
    except Exception as e:
        print("get_video_url_from_api error:", e)
        return None

@bot.message_handler(commands=['start'])
def start_msg(m):
    bot.reply_to(m, "أرسل رابط فيديو تيك توك أو انستغرام (حتى الروابط المختصرة vm.tiktok.com) وسأحاول تحميله لك بدون علامة مائية.")

@bot.message_handler(func=lambda m: True)
def handle_message(m):
    text = m.text.strip()
    chat_id = m.chat.id

    bot.send_message(chat_id, "🔎 جاري فحص الرابط...")

    # 1) تأكيد أنه رابط
    if not (text.startswith("http://") or text.startswith("https://")):
        bot.send_message(chat_id, "❌ الرجاء إرسال رابط كاملاً يبدأ بـ http:// أو https://")
        return

    # 2) وسّع الرابط إذا لزم
    final = expand_url(text)
    if not final:
        bot.send_message(chat_id, "❌ فشل في توسيع الرابط. جرّب رابط مباشر من تيك توك (Copy Link) أو حاول لاحقًا.")
        return

    # 3) تأكيد الدومين المدعوم (تكملة: يمكنك إضافة دومينات أخرى إذا لزم)
    allowed_domains = ["tiktok.com", "vm.tiktok.com", "instagram.com", "www.instagram.com", "youtu.be", "youtube.com"]
    if not any(d in final for d in allowed_domains):
        bot.send_message(chat_id, "❌ هذا النوع من الروابط غير مدعوم حالياً. أرسل رابط تيك توك أو انستغرام.")
        return

    bot.send_message(chat_id, "⬇️ جاري البحث عن رابط التحميل... انتظر قليلاً")

    # 4) اطلب من الـ API رابط الفيديو النهائي
    video_url = get_video_url_from_api(final)
    if not video_url:
        bot.send_message(chat_id, "❌ الرابط غير صالح أو حدث خطأ عند استخراج الفيديو. جرّب رابط آخر (استخدم 'Copy Link' من تطبيق تيك توك).")
        return

    # 5) إرسال الفيديو (نحاول أولاً إرسال كـ video عن طريق URL)
    try:
        bot.send_video(chat_id, video_url)
    except Exception as e:
        print("send_video error:", e)
        # كحل بديل: أرسل الرابط المباشر للفيديو ليحمّله المستخدم بنفسه
        bot.send_message(chat_id, f"✅ وجدت رابط الفيديو لكن حدث مشكلة في الإرسال التلقائي.\nرابط مباشر: {video_url}")

# تشغيل البوت
if __name__ == "__main__":
    print("Bot started")
    bot.polling(none_stop=True)