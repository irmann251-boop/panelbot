import sqlite3
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8783322451:AAHKkmKEXaDK7zD9rfNaaxSik8qy8yFRLok"
ADMIN_ID = 6932275113  #

================= DATABASE =================

conn = sqlite3.connect("bot.db", check_same_thread=False)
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

================= START =================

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

================= MENU BUTTON =================

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
user = update.message.from_user
text = update.message.text

cursor.execute("SELECT saldo, total_beli, total_transaksi FROM users WHERE user_id=?",  
               (user.id,))  
data = cursor.fetchone()  

if text == "💰 Saldo":  
    await update.message.reply_text(f"💰 Saldo kamu sekarang: Rp {data[0]}")  

elif text == "📊 Profil":  
    await update.message.reply_text(f"""

📊 PROFIL

ID : {user.id}
Username : @{user.username}
Saldo : Rp {data[0]}
Total Beli : {data[1]}
Total Transaksi : Rp {data[2]}
""")

elif text == "📦 Beli":  
    await update.message.reply_text("📦 Menu pembelian coming soon...")  

elif text == "👑 Admin Panel" and user.id == ADMIN_ID:  
    await update.message.reply_text("👑 Admin Panel Aktif")  

else:  
    await update.message.reply_text("Menu tidak dikenali.")

================= ADD SALDO (ADMIN ONLY) =================

async def addsaldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
user = update.message.from_user

if user.id != ADMIN_ID:  
    await update.message.reply_text("Kamu bukan admin.")  
    return  

try:  
    target_id = int(context.args[0])  
    amount = int(context.args[1])  

    cursor.execute("UPDATE users SET saldo = saldo + ? WHERE user_id=?",  
                   (amount, target_id))  
    conn.commit()  

    await update.message.reply_text("Saldo berhasil ditambahkan.")  
except:  
    await update.message.reply_text("Format salah.\nContoh: /addsaldo 123456789 50000")

================= RUN BOT =================

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addsaldo", addsaldo))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, menu))

app.run_polling()
