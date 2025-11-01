import os
from telegram import Bot, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo, Update
from telegram.ext import Updater, CommandHandler, CallbackContext

# Токен бота и URL WebApp
BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "http://127.0.0.1:8000/web/")

if not BOT_TOKEN:
    print("Ошибка: BOT_TOKEN не задан. Установите переменную окружения BOT_TOKEN перед запуском бота.")
    exit(1)

if not WEBAPP_URL.startswith("http"):
    print("Предупреждение: WEBAPP_URL кажется некорректным. Убедитесь, что задан https-URL для WebApp (напр., через ngrok).")

# Обработчик команды /start
def start(update: Update, context: CallbackContext):
    kb = [
        [KeyboardButton("Играть с Робином", web_app=WebAppInfo(url=WEBAPP_URL))]
    ]
    markup = ReplyKeyboardMarkup(kb, resize_keyboard=True)
    update.message.reply_text(
        "Привет! Нажми кнопку ниже, чтобы открыть игру в WebApp.",
        reply_markup=markup
    )

# Создаем Updater и Dispatcher
updater = Updater(token=BOT_TOKEN, use_context=True)
dispatcher = updater.dispatcher

# Добавляем обработчик
dispatcher.add_handler(CommandHandler("start", start))

# Запуск бота
if __name__ == "__main__":
    print("Бот запускается... В Telegram отправь /start")
    updater.start_polling()
    updater.idle()
