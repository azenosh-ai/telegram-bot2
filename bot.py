import os
import time
import threading
import requests
from flask import Flask, request

app = Flask(__name__)

# ضع التوكن الخاص بك هنا
TELEGRAM_BOT_TOKEN = "8608087416:AAH5rBDLZnekav44B4iWu_Ubn_zgjQ66eZ8"
WEBHOOK_URL = "https://telegram-bot2-2-r1kk.onrender.com/webhook"

def send_telegram_message(chat_id, text, parse_mode=None):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode
    requests.post(url, json=payload)

def monitor_instagram(chat_id, username):
    target_url = f"https://www.instagram.com/{username}/"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    account_was_down = False
    
    while True:
        try:
            response = requests.get(target_url, headers=headers)
            
            # التحقق مما إذا كان الحساب معطلاً أو غير متوفر
            if response.status_code != 200 or "Sorry, this page isn't available." in response.text:
                account_was_down = True
            else:
                # إذا كان الحساب كان معطلاً وعاد للعمل الآن
                if account_was_down:
                    current_time = time.strftime("%Y-%m-%d %H:%M:%S")
                    # إنشاء رابط مخفي يظهر فيه اليوزر فقط ككلمة ضغط
                    user_link = f"<a href='https://www.instagram.com/{username}/'>{username}</a>"
                    message = f"Unbaand: {user_link} : مع التاريخ {current_time}"
                    
                    send_telegram_message(chat_id, message, parse_mode="HTML")
                    break # إنهاء المراقبة بعد الإرسال الناجح
            
        except Exception as e:
            print(f"Error checking account: {e}")
            
        time.sleep(60) # الفحص كل دقيقة

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    if "message" in data:
        chat_id = data["message"]["chat"]["id"]
        text = data["message"].get("text", "")
        
        if text.startswith("/add"):
            parts = text.split(" ")
            if len(parts) > 1:
                username = parts[1].strip("@")
                
                # إظهار اليوزر فقط ككلمة ضغط قابلة للتحويل بدون الرابط الطويل
                user_link = f"<a href='https://www.instagram.com/{username}/'>{username}</a>"
                reply_msg = (
                    f"تم إضافة الحساب بنجاح! ✅\n"
                    f"📌 الحساب المراقب: {user_link}\n"
                    f"⏳ سيتم إعلامك فور عودته."
                )
                send_telegram_message(chat_id, reply_msg, parse_mode="HTML")
                
                # بدء المراقبة في الخلفية
                threading.Thread(target=monitor_instagram, args=(chat_id, username)).start()
            else:
                send_telegram_message(chat_id, "❌ الرجاء كتابة اليوزر بشكل صحيح بعد الأمر، هكذا:\n/add username")
                
    return "OK", 200

# ضع توكن البوت الحقيقي الخاص بك بين علامتي التنصيص
TELEGRAM_BOT_TOKEN = "8608087416:AAH5rBDLZnekav44B4iWu_Ubn_zgjQ66eZ8"

# هذا هو رابط سيرفرك جاهز وموضوع في مكانه الصحيح
WEBHOOK_URL = "https://telegram-bot2-2-r1kk.onrender.com/webhook"

    
    import os

if __name__ == "__main__":
  port = int(os.environ.get("PORT", 5000))
  app.run(host="0.0.0.0", port=port)

  
