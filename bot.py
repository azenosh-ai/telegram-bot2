from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import json
import os

TOKEN = "8971975829:AAF59sLD7tFYjOxbRjGSkEV2SOG3Shy2rtI"
DB = "watchlist.json"

def load():
    if not os.path.exists(DB):
        return []
    with open(DB, "r") as f:
        return json.load(f)

def save(data):
    with open(DB, "w") as f:
        json.dump(data, f)

async def watch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("استخدم: /watch اسم")
        return

    item = context.args[0]
    data = load()

    if item not in data:
        data.append(item)
        save(data)

    await update.message.reply_text(f"تمت إضافة: {item}")

async def list_items(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load()
    if not data:
        await update.message.reply_text("لا توجد عناصر.")
    else:
        await update.message.reply_text("\n".join(data))

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("watch", watch))
app.add_handler(CommandHandler("list", list_items))

app.run_polling()
