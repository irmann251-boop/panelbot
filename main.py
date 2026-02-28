import sqlite3
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os

TOKEN = os.environ.get("TOKEN")

conn = sqlite3.connect("panel.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    saldo INTEGER DEFAULT 0,
    total_beli INTEGER DEFAULT 0,
    total_transaksi INTEGER DEFAULT 0
)
""")
conn.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    cursor.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
                   (user.id, user.username))
    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_user = cursor.fetchone()[0]

    cursor.execute("SELECT saldo, total_beli, total_transaksi FROM users WHERE user_id=?",
                   (user.id,))
    data = cursor.fetchone()

    keyboard = [
        ["📦 Beli", "💰 Saldo"],
        ["📊 Profil"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    text = f"""
Halo {user.first_name} 👋

Total User Bot : {total_user}

ID : {user.id}
Username : @{user.username}
Saldo : Rp {data[0]}
Total Beli : {data[1]}
Total Transaksi : Rp {data[2]}
"""

    await update.message.reply_text(text, reply_markup=reply_markup)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.run_polling()
