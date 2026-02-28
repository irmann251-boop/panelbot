import sqlite3
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os

TOKEN = os.environ.get("TOKEN")
ADMIN_ID = 6932275113

# DATABASE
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

# START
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

    if user.id == ADMIN_ID:
        keyboard = [
            ["📦 Beli", "💰 Saldo"],
            ["📊 Profil"],
            ["👑 Admin Panel"]
        ]
    else:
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

# MENU
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.message.from_user.id

    if text == "💰 Saldo":
        cursor.execute("SELECT saldo FROM users WHERE user_id=?", (user_id,))
        saldo = cursor.fetchone()[0]
        await update.message.reply_text(f"Saldo kamu: Rp {saldo}")

    elif text == "📊 Profil":
        cursor.execute("SELECT saldo, total_beli, total_transaksi FROM users WHERE user_id=?", (user_id,))
        data = cursor.fetchone()
        await update.message.reply_text(
            f"Saldo: Rp {data[0]}\nTotal Beli: {data[1]}\nTotal Transaksi: Rp {data[2]}"
        )

    elif text == "👑 Admin Panel" and user_id == ADMIN_ID:
        await update.message.reply_text("Admin aktif 🔥\nKetik: /addsaldo ID JUMLAH")
async def addsaldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    try:
        user_id = int(context.args[0])
        jumlah = int(context.args[1])

        cursor.execute("UPDATE users SET saldo = saldo + ? WHERE user_id=?", (jumlah, user_id))
        conn.commit()

        await update.message.reply_text(f"Berhasil tambah saldo Rp {jumlah} ke {user_id}")

    except:
        await update.message.reply_text("Format salah.\nContoh: /addsaldo ID JUMLAH")
# RUN
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addsaldo", addsaldo))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, menu))
app.run_polling()
