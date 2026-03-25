# config.py
import os
from dotenv import load_dotenv

# Загрузка переменных окружения из .env файла
load_dotenv()

# Ключи API и токен бота
BOT_TOKEN = os.getenv("BOT_TOKEN")
AUTHORIZATION_KEY = os.getenv("AUTHORIZATION_KEY")
CLIENT_ID = os.getenv("CLIENT_ID")

# Настройки логирования
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Настройки базы данных
DB_NAME = "messages.db"

# Настройки вебхука
WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "0.0.0.0")
WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", 8080))
WEBHOOK_URL_PATH = f"/{BOT_TOKEN}"
WEBHOOK_URL = os.getenv("WEBHOOK_URL")


# Валидация обязательных переменных
if not all([BOT_TOKEN, AUTHORIZATION_KEY]):
    raise ValueError("Missing required environment variables: BOT_TOKEN, AUTHORIZATION_KEY")
