from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

BOT_TOKEN = "8406209972:AAE2Hzn9k7KBs15DPQZk8HT5bSoh0RXdh-E"
ADMIN_ID = 123456789  # CHANGE THIS TO YOUR TELEGRAM ID
TASK_CHANNEL = "@yourchannelusername"  # CHANGE THIS TO YOUR CHANNEL
MIN_WITHDRAW = 500
TASK_REWARD = 100
REF_REWARD = 50

users = {}
completed_tasks = set()

def get_user(uid):
    if uid not in users:
        users[uid] = {
            "balance": 0,
            "referrals": 0,
            "referred_by": None,
            "withdraw_requested": False
        }
    return users[uid]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    args = context.args
    user = get_user(uid)

    if args and user["referred_by"] is None:
        try:
            ref_id = int(args[0])
            if ref_id != uid and ref_id in users:
                user["referred_by"] = ref_id
                users[ref_id]["referrals"] += 1
                users[ref_id]["balance"] += REF_REWARD
        except:
            pass

    await update.message.reply_text(
        "Welcome to TASK BOT\n\n"
        "/tasks - View tasks\n"
        "/balance - Check balance\n"
        "/referral - Get referral link\n"
        "/withdraw - Request withdrawal"
    )

async def tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Join Channel (+100)", callback_data="task_join")]
    ]
    await update.message.reply_text(
        "Available Tasks",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"Your balance: {get_user(uid)['balance']}")

async def referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    link = f"https://t.me/{context.bot.username}?start={uid}"
    await update.message.reply_text(f"Your referral link:\n{link}")

async def withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user = get_user(uid)

    if user["balance"] < MIN_WITHDRAW:
        await update.message.reply_text("Minimum withdrawal not reached")
        return

    if user["withdraw_requested"]:
        await update.message.reply_text("Withdrawal already requested")
        return

    user["withdraw_requested"] = True
    await update.message.reply_text("Withdrawal request sent")

    await context.bot.send_message(
        ADMIN_ID,
        f"Withdrawal Request\nUser: {uid}\nBalance: {user['balance']}"
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    key = f"{uid}_join"

    if key in completed_tasks:
        await query.edit_message_text("Task already completed")
        return

    try:
        member = await context.bot.get_chat_member(TASK_CHANNEL, uid)
        if member.status not in ("member", "administrator", "creator"):
            await query.edit_message_text("Join the channel first")
            return
    except:
        await query.edit_message_text("Verification failed")
        return

    completed_tasks.add(key)
    users[uid]["balance"] += TASK_REWARD
    await query.edit_message_text(f"Task completed. Balance: {users[uid]['balance']}")

async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    try:
        uid = int(context.args[0])
        users[uid]["balance"] = 0
        users[uid]["withdraw_requested"] = False
        await update.message.reply_text("Withdrawal approved")
    except:
        await update.message.reply_text("Usage: /approve USER_ID")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("tasks", tasks))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("referral", referral))
    app.add_handler(CommandHandler("withdraw", withdraw))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.run_polling()

if __name__ == "__main__":
    main()
