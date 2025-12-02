import datetime
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import asyncio
import database

TOKEN = "BURAYA_BOT_TOKENI_YAZ"
ADMIN_ID = 7307580684  # Admin

MENU = ReplyKeyboardMarkup([
    ["🎯 Günün Kuponu", "📜 Kupon Geçmişi"],
    ["📞 Admin ile İletişim"]
], resize_keyboard=True)

ADMIN_MENU = ReplyKeyboardMarkup([
    ["➕ Kupon Ekle", "👑 VIP Ver"],
    ["❌ VIP Kaldır", "📢 Duyuru"],
    ["📊 Kullanıcı Sayısı"]
], resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username

    await database.add_user(user_id, username)

    if user_id == ADMIN_ID:
        await update.message.reply_text("Admin Paneline Hoş Geldin", reply_markup=ADMIN_MENU)
    else:
        await update.message.reply_text("Hoş geldin kanks! 🎰", reply_markup=MENU)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id

    if user_id == ADMIN_ID:
        if text == "➕ Kupon Ekle":
            await update.message.reply_text("Kuponu yaz kanks:")
            context.user_data["state"] = "add_coupon"
            return
        if text == "👑 VIP Ver":
            await update.message.reply_text("VIP verilecek kullanıcı ID’sini yaz:")
            context.user_data["state"] = "add_vip"
            return
        if text == "❌ VIP Kaldır":
            await update.message.reply_text("VIP kaldırılacak kullanıcı ID’sini yaz:")
            context.user_data["state"] = "remove_vip"
            return
        if text == "📢 Duyuru":
            await update.message.reply_text("Duyuruyu yaz:")
            context.user_data["state"] = "broadcast"
            return
        if text == "📊 Kullanıcı Sayısı":
            await update.message.reply_text("Bu özellik birazdan eklenecek.")
            return

        if context.user_data.get("state") == "add_coupon":
            await database.add_coupon(text, datetime.date.today().isoformat())
            context.user_data.clear()
            await update.message.reply_text("Kupon eklendi.")
            return

        if context.user_data.get("state") == "add_vip":
            await database.set_vip(int(text), 1)
            context.user_data.clear()
            await update.message.reply_text("VIP verildi.")
            return

        if context.user_data.get("state") == "remove_vip":
            await database.set_vip(int(text), 0)
            context.user_data.clear()
            await update.message.reply_text("VIP kaldırıldı.")
            return

        if context.user_data.get("state") == "broadcast":
            context.user_data.clear()
            await update.message.reply_text("Duyuru gönderildi (şimdilik test).")
            return

    if text == "📞 Admin ile İletişim":
        await update.message.reply_text("Admin: @MehmetAli")

    if text == "🎯 Günün Kuponu":
        if await database.is_vip(user_id):
            kupon = await database.get_latest_coupon()
            if kupon:
                await update.message.reply_text("Günün Kuponu:\n\n" + kupon)
            else:
                await update.message.reply_text("Henüz kupon eklenmemiş.")
        else:
            await update.message.reply_text("Bu özellik VIP kullanıcılar içindir.")

    if text == "📜 Kupon Geçmişi":
        if await database.is_vip(user_id):
            rows = await database.get_coupon_history()
            if not rows:
                await update.message.reply_text("Henüz kupon geçmişi yok.")
            else:
                msg = "\n\n".join([f"{d}\n{t}" for d, t in rows])
                await update.message.reply_text("Kupon Geçmişi:\n\n" + msg)
        else:
            await update.message.reply_text("Bu özellik VIP kullanıcılar içindir.")

async def main():
    await database.setup_db()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
