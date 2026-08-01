from datetime import datetime
import threading
import time
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# ضع هنا توكن البوت الخاص بك فقط
TELEGRAM_BOT_TOKEN = "8961743139:AAHdZDD-bhYCqpKa_gZqU3TwzdtQpMqNf5Y"
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def send_message(chat_id, text):
  url = f"{TELEGRAM_API_URL}/sendMessage"
  payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
  requests.post(url, json=payload)


# دالة مراقبة الحساب في الخلفية
def monitor_account(username, chat_id):
  instagram_url = f"https://www.instagram.com/{username}/"

  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
          " like Gecko) Chrome/115.0.0.0 Safari/537.36"
      )
  }

  print(f"بدء مراقبة الحساب: {instagram_url}")

  while True:
    try:
      response = requests.get(instagram_url, headers=headers)

      # إذا عاد الحساب وأصبح الرد 200 ولم تظهر صفحة الحذف
      if response.status_code == 200:
        if (
            "The link you followed may be broken" not in response.text
            and "Sorry, this page isn't available." not in response.text
        ):
          current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
          message = f"Unbaand: {username} : مع التاريخ {current_time}"

          # إرسال الإشعار إلى نفس الشات الذي أرسل الأمر
          send_message(chat_id, message)
          print(f"تم اكتشاف عودة الحساب وتم إرسال الإشعار: {username}")
          break  # إيقاف المراقبة بعد عودة الحساب
    except Exception as e:
      print(f"خطأ أثناء فحص الحساب {username}: {e}")

    # الانتظار لمدة 5 دقائق (300 ثانية) قبل إعادة الفحص لتجنب الحظر
    time.sleep(300)


# مسار استقبال رسائل البوت (Webhook)
@app.route("/webhook", methods=["POST"])
def telegram_webhook():
  update = request.json

  if "message" in update:
    chat_id = update["message"]["chat"]["id"]
    text = update["message"].get("text", "")

    # عند إرسال أمر /add username
    if text.startswith("/add"):
      parts = text.split(" ")
      if len(parts) > 1:
        # استخراج اليوزر وتنظيفه من علامة @ إن وجدت
        username = parts[1].strip().replace("@", "")
        instagram_url = f"https://www.instagram.com/{username}/"

        reply_message = (
            f"✅ تم إضافة الحساب بنجاح!\n🔗 رابط المراقبة:"
            f" `{instagram_url}`\n⏳ سيتم إعلامك فور عودته."
        )

        # تشغيل المراقبة في خلفية السيرفر مع تمرير الـ chat_id الخاص بك تلقائياً
        thread = threading.Thread(
            target=monitor_account, args=(username, chat_id)
        )
        thread.daemon = True
        thread.start()

      else:
        reply_message = (
            "⚠️ الرجاء كتابة اليوزر بشكل صحيح بعد الأمر، هكذا:\n`/add"
            " username`"
        )

      send_message(chat_id, reply_message)

  return jsonify({"status": "ok"}), 200


# ضع التوكن الخاص بك هنا لكي يتم ربط الويب هوك تلقائياً عند التشغيل
TELEGRAM_BOT_TOKEN = "8961743139:AAHdZDD-bhYCqpKa_gZqU3TwzdtQpMqNf5Y"
WEBHOOK_URL = "https://telegram-bot2-2-r1kk.onrender.com/webhook"

# أمر الربط التلقائي
import requests
requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/setWebhook?url={WEBHOOK_URL}")

import os

if __name__ == "__main__":
  port = int(os.environ.get("PORT", 5000))
  app.run(host="0.0.0.0", port=port)

