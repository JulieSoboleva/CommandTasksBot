"""
Настройки бота: токен и путь к файлу SQLite.
Значения читаются из переменных окружения (файл .env подхватывается в main).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Загружаем .env из корня проекта (рядом с main.py)
_BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(_BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
# Если прямой доступ к api.telegram.org недоступен — HTTP(S)-прокси (как в браузере)
# Пример: http://127.0.0.1:7890  (поддерживается стандартная переменная HTTPS_PROXY)
_TELEGRAM_PROXY = os.getenv("TELEGRAM_PROXY", "").strip()
TELEGRAM_PROXY = _TELEGRAM_PROXY or os.getenv("HTTPS_PROXY", "").strip()
# Таймаут HTTP-запросов к Telegram (секунды)
TELEGRAM_REQUEST_TIMEOUT = float(os.getenv("TELEGRAM_REQUEST_TIMEOUT", "60"))
# Сколько раз повторить подключение при сетевой ошибке на старте
TELEGRAM_CONNECT_RETRIES = int(os.getenv("TELEGRAM_CONNECT_RETRIES", "5"))
TELEGRAM_RETRY_DELAY_SEC = float(os.getenv("TELEGRAM_RETRY_DELAY_SEC", "5"))
# Файл базы лежит в корне проекта
DB_PATH = _BASE_DIR / "tasks.db"
