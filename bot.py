import telebot
from telebot import types
import sqlite3
import os

# --- بياناتك الأساسية ---
API_TOKEN = '8465745640:AAE0LigKN5o7ve_HUNuHeBGiBohberZex-U'
ADMIN_ID = 8450202743
CHANNEL_USERNAME = 'tik150b' 

bot = telebot.TeleBot(API_TOKEN)

# --- إعداد قاعدة البيانات ---
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, points INTEGER DEFAULT 0)')
    c.execute('CREATE TABLE IF NOT EXISTS videos (id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT, owner_id INTEGER, status TEXT DEFAULT "pending", views_done INTEGER DEFAULT 0)')
    c.execute('CREATE TABLE IF NOT EXISTS logs (user_id INTEGER, video_id INTEGER)')
    conn.commit()
    conn.close()

init_db()

# فحص الاشتراك الإجباري
def is_subscribed(user_id):
    try:
        status = bot.get_chat_member(f"@{CHANNEL_USERNAME}", user_id).status
        return status in ['creator', 'administrator', 'member']
    except:
        return False

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('INSERT OR IGNORE INTO users (user_id, points) VALUES (?, ?)', (user_id, 0))
    conn.commit()
    conn.close()

    if not is_subscribed(user_id):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("اشترك هنا 📢", url=f"https://t.me/{CHANNEL_USERNAME}"))
        markup.add(types.InlineKeyboardButton("تحقق من الاشتراك ✅", callback_data="verify"))
        return bot.send_message(message.chat.id, "يجب أن تشترك في القناة أولاً لاستخدام البوت!", reply_markup=markup)

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("💰 كسب نقاط", "🚀 طلب مشاهدات", "📊 إحصائياتي")
    bot.send_message(message.chat.id, "أهلاً بك في نظام رشق المشاهدات! اختر من القائمة:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "verify")
def verify_sub(call):
    if is_subscribed(call.from_user.id):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        start(call.message)
    else:
        bot.answer_callback_query(call.id, "ما زلت غير مشترك في القناة! ❌", show_alert=True)

# تشغيل البوت باستمرار
if __name__ == "__main__":
    print("Bot is starting on Render...")
    bot.infinity_polling()
