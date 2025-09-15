

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# 🔑 токен бота
TOKEN = "8250014917:AAGSxGtqy4OkeYLHvxjGNBVVsni15yisE2k"

# 📌 список админов
ADMIN_IDS = [48454167, 539448629, 531743032]  

# --- Данные по мерчу ---
merch_items = [
    {"name": "Футболка obraza net band", "photo": "https://iili.io/KI7CCw7.jpg", "desc": "Стоимость: 3000 руб. Доставка оплачивается отдельно. Подробнее на сайте или в чате"},
    {"name": "Футболка Кабинет психолога", "photo": "https://iili.io/KI7InEX.jpg", "desc": "Стоимость: 3000 руб. Доставка оплачивается отдельно. Подробнее на сайте или в чате"},
    {"name": "Чай Шу Пуэр круглый", "photo": "https://iili.io/KI7urBI.jpg", "desc": "Стоимость: 3000 руб. Доставка оплачивается отдельно. Подробнее на сайте или в чате"},
    {"name": "Чай Шу Пуэр маленький", "photo": "https://iili.io/KI7REiB.jpg", "desc": "Стоимость: 3000 руб. Доставка оплачивается отдельно. Подробнее на сайте или в чате"},
]

# --- Команда /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Йо! Вот тут за шмот и не только:")

    for item in merch_items:
        keyboard = [[InlineKeyboardButton("🛒 Заказать", callback_data=f"order_{item['name']}")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_photo(
            photo=item["photo"],
            caption=f"{item['name']}\n\n{item['desc']}",
            reply_markup=reply_markup
        )

# --- Обработка кнопок заказа ---
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data.startswith("order_"):
        item_name = query.data.replace("order_", "")

        # Подтверждение пользователю
        await query.message.reply_text(
            f"✅ Спасибо! Мы скоро свяжемся с вами, чтобы подтвердить заказ *{item_name}*.",
            parse_mode="Markdown"
        )

        # Уведомление всем админам
        for admin_id in ADMIN_IDS:
            await context.bot.send_message(
                chat_id=admin_id,
                text=f"📢 Новый заказ!\nКлиент: @{query.from_user.username}\nТовар: {item_name}"
            )

# --- Команда /chat ---
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💬 Напишите нам здесь, и мы поможем с вашим заказом."
    )

# --- Пересылка любых сообщений от клиента ---
async def forward_to_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    username = update.message.from_user.username or update.message.from_user.first_name

    for admin_id in ADMIN_IDS:
        await context.bot.send_message(
            chat_id=admin_id,
            text=f"📨 Сообщение от @{username}:\n\n{user_message}"
        )

    await update.message.reply_text("✅ Ваше сообщение отправлено администратору.")

# --- Запуск бота ---
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("chat", chat))
app.add_handler(CallbackQueryHandler(button_handler))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_to_admin))

print("🤖 Bot is running...")
app.run_polling()
