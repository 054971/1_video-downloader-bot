import os
import telebot
import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TOKEN")  #  "8299021609:AAFUqShx6WcWGd-Z25dd1P_CRcv0HwL0xBU"خليه في Environment variables (Render/Railway)
if not TOKEN:
    logger.error("TOKEN not found in environment variables.")
bot = telebot.TeleBot(TOKEN, parse_mode=None)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def expand_url(url: str, timeout=10) -> str:
    """
    يحاول توسيع الروابط المختصرة عبر تتبع Redirects.
    يعيد الرابط النهائي إن نجح، أو نفس الرابط لو لم يتغيّر.
    """
    try:
        # استخدم HEAD أولًا لأنّه أخف، ثم GET إذا لم يسفر عن النتيجة
        r = requests.head(url, allow_redirects=True, timeout=timeout, headers=HEADERS)
        final = r.url if r.status_code < 400 else None
        if final and final != url:
            logger.info(f"Expanded by HEAD: {url} -> {final}")
            return final
        # تجربة GET كخطة احتياطية
        r2 = requests.get(url, allow_redirects=True, timeout=timeout, headers=HEADERS)
        final2 = r2.url
        logger.info(f"Expanded by GET: {url} -> {final2}")
        return final2 or url
    except Exception as e:
        logger.warning(f"expand_url failed for {url}: {e}")
        return url

def try_extract_video(expanded_url: str):
    """
    يحاول استخراج رابط الفيديو باستخدام API (نفس الAPI المستخدم سابقاً).
    إن فشل يمكن توسيعها لاحقاً لتجربة APIs أخرى.
    تُعيد dict أو None.
    """
    # هنا نقوم باستدعاء الـ API الذي تستخدمه؛ إذا لم يعمل يمكنك تغييره
    api = f"https://api.giftedapis.com/api/download?url={expanded_url}"
    try:
        r = requests.get(api, timeout=15, headers=HEADERS)
        r.raise_for_status()
        data = r.json()
        # التحقق من وجود المفتاح result.video
        if isinstance(data, dict) and data.get("result") and data["result"].get("video"):
            return data["result"]
        logger.info(f"API returned but no video key: {data}")
        return None
    except Exception as e:
        logger.warning(f"API request failed: {e}")
        return None

@bot.message_handler(commands=['start'])
def start(msg):
    bot.reply_to(msg, "أرسل رابط فيديو من تيك توك أو انستقرام، سأحاول تنزيله بدون علامة مائية.\nمهم: استخدم 'Copy Link' من تطبيق التيك توك للحصول على أفضل نتيجة.")

@bot.message_handler(func=lambda m: True)
def handle_message(message):
    url = message.text.strip()
    chat_id = message.chat.id

    bot.send_message(chat_id, "🔎 جاري فحص الرابط...")
    logger.info(f"Received URL: {url}")

    # 1) حاول توسيع الروابط المختصرة (vm.tiktok.com - vt.tiktok.com الخ)
    expanded = expand_url(url)

    # إن لم يتغير رابط الإدخال وحسبته قصيرًا لكن لم يتم توسيعه فنعطي المستخدم نصيحة
    if expanded == url and ("vm.tiktok.com" in url or "vt.tiktok.com" in url):
        bot.send_message(chat_id,
                         "⚠️ الرابط المختصر استلمناه لكن لم نتمكن من توسيعه آليًا.\n"
                         "جرّب فتح الرابط في المتصفح ثم استخدم 'Copy Link' من تطبيق TikTok للحصول على الرابط الطويل، ثم أرسله.")
        return

    bot.send_message(chat_id, "⬇️ جاري البحث عن رابط التحميل... انتظر قليلاً")

    # 2) جرّب استخراج الفيديو بواسطة الـ API
    result = try_extract_video(expanded)

    if result and result.get("video"):
        video_url = result["video"]
        try:
            bot.send_message(chat_id, "• جاري إرسال الفيديو، انتظر...")
            bot.send_video(chat_id, video_url)
            logger.info(f"Sent video: {video_url}")
        except Exception as e:
            logger.error(f"Failed to send video: {e}")
            bot.send_message(chat_id, "❌ للأسف حصل خطأ عند إرسال الفيديو. جرب رابط آخر.")
    else:
        # فشل الاستخراج — حاول نُعيد توجيه المستخدم بطريقة واضحة
        bot.send_message(chat_id,
                         "❌ الرابط غير صالح أو حدث خطأ عند استخراج الفيديو.\n"
                         "نصائح:\n"
                         "• افتح الفيديو في تطبيق TikTok → اضغط مشاركة → Copy Link ثم أرسله.\n"
                         "• تأكد أن الرابط يبدأ بـ https://www.tiktok.com/ (ليس vm.tiktok.com).")
        logger.info(f"Extraction failed for expanded url: {expanded}")

if __name__ == "__main__":
    logger.info("Bot started (polling)...")
    bot.polling(none_stop=True)