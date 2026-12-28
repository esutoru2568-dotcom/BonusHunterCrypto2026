"""
Bonus Hunter — safe demo Telegram bot.
Tracks simulated bonus points only; no wallet, exchange, or real crypto transactions.

Setup:
  1) Install Python 3.10+
  2) pip install python-telegram-bot==21.10
  3) Create a bot with Telegram's official BotFather and set:
       BOT_TOKEN="your token"
  4) Run:
       python bonus_hunter_bot.py

The daily button awards demo points once per UTC day. Offers are illustrative.
"""

import os
import sqlite3
from datetime import datetime, timezone
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes,
)

DB_PATH = os.getenv("BONUS_DB", "bonus_hunter.sqlite3")
DEMO_DAILY_POINTS = 10

DEMO_OFFERS = [
    ("Daily demo check-in", "10 demo points/day", "SIMULATED"),
    ("Weekly activity challenge", "50 demo points/week", "SIMULATED"),
    ("Learning activity", "25 demo points (illustrative)", "SIMULATED"),
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            points INTEGER NOT NULL DEFAULT 0,
            last_daily TEXT
        )
    """)
    conn.commit()
    return conn

def ensure_user(user_id: int):
    with db() as conn:
        conn.execute("INSERT OR IGNORE INTO users(user_id) VALUES (?)", (user_id,))
        conn.commit()

def get_user(user_id: int):
    ensure_user(user_id)
    with db() as conn:
        return conn.execute(
            "SELECT points, last_daily FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎁 Demo offers", callback_data="offers")],
        [InlineKeyboardButton("🪙 Demo balance", callback_data="balance")],
        [InlineKeyboardButton("📅 Daily demo check-in", callback_data="daily")],
    ]
    await update.message.reply_text(
        "Welcome to Bonus Hunter!\\n\\n"
        "This is a simulation: points are fictional and cannot be withdrawn "
        "or exchanged for cryptocurrency.\\n"
        "Choose an option:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

async def offers_text():
    lines = ["🎁 Illustrative demo offers:"]
    for name, reward, label in DEMO_OFFERS:
        lines.append(f"• {name} — {reward} [{label}]")
    lines.append("\\nThese are sample entries, not real offers.")
    return "\\n".join(lines)

async def offers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(await offers_text())

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    points, _ = get_user(update.effective_user.id)
    await update.message.reply_text(f"🪙 Demo balance: {points} fictional points")

async def daily(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    today = datetime.now(timezone.utc).date().isoformat()
    ensure_user(user_id)
    with db() as conn:
        row = conn.execute(
            "SELECT points, last_daily FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        points, last_daily = row
        if last_daily == today:
            msg = "You've already collected today's demo points. Try again tomorrow (UTC)."
        else:
            conn.execute(
                "UPDATE users SET points = points + ?, last_daily = ? WHERE user_id = ?",
                (DEMO_DAILY_POINTS, today, user_id),
            )
            conn.commit()
            msg = f"✅ Added {DEMO_DAILY_POINTS} fictional demo points. No real funds involved."
    await update.message.reply_text(msg)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "offers":
        await query.edit_message_text(await offers_text())
    elif query.data == "balance":
        points, _ = get_user(user_id)
        await query.edit_message_text(f"🪙 Demo balance: {points} fictional points")
    elif query.data == "daily":
        today = datetime.now(timezone.utc).date().isoformat()
        ensure_user(user_id)
        with db() as conn:
            points, last_daily = conn.execute(
                "SELECT points, last_daily FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
            if last_daily == today:
                msg = "You've already collected today's demo points. Try again tomorrow (UTC)."
            else:
                conn.execute(
                    "UPDATE users SET points = points + ?, last_daily = ? WHERE user_id = ?",
                    (DEMO_DAILY_POINTS, today, user_id),
                )
                conn.commit()
                msg = f"✅ Added {DEMO_DAILY_POINTS} fictional demo points. No real funds involved."
        await query.edit_message_text(msg)

def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Set BOT_TOKEN environment variable with your Telegram bot token.")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("offers", offers))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("daily", daily))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bonus Hunter demo bot is running. Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()
