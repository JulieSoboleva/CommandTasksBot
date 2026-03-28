"""
Точка входа: загрузка настроек, инициализация БД, запуск polling.
"""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.exceptions import TelegramNetworkError
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import (
    BOT_TOKEN,
    TELEGRAM_CONNECT_RETRIES,
    TELEGRAM_PROXY,
    TELEGRAM_REQUEST_TIMEOUT,
    TELEGRAM_RETRY_DELAY_SEC,
)
from bot.database.repository import init_db
from bot.handlers import register_handlers


async def _wait_for_telegram(bot: Bot) -> None:
    """Повторяет get_me при сбоях сети на старте (часто помогает при нестабильном канале)."""
    last_exc: TelegramNetworkError | None = None
    for attempt in range(1, TELEGRAM_CONNECT_RETRIES + 1):
        try:
            me = await bot.get_me()
            logging.info("Подключено к Telegram API, бот: @%s", me.username)
            return
        except TelegramNetworkError as e:
            last_exc = e
            if attempt >= TELEGRAM_CONNECT_RETRIES:
                break
            logging.warning(
                "Сеть Telegram недоступна (попытка %s/%s): %s. Повтор через %s с…",
                attempt,
                TELEGRAM_CONNECT_RETRIES,
                e,
                TELEGRAM_RETRY_DELAY_SEC,
            )
            await asyncio.sleep(TELEGRAM_RETRY_DELAY_SEC)
    logging.error(
        "Не удалось подключиться к api.telegram.org. Варианты: проверить интернет и "
        "антивирус/файрвол; при блокировке Telegram — задать в .env TELEGRAM_PROXY "
        "(HTTP-прокси, например локальный VPN: http://127.0.0.1:7890)."
    )
    assert last_exc is not None
    raise last_exc


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if not BOT_TOKEN:
        logging.error("Не задан BOT_TOKEN в переменных окружения или .env")
        sys.exit(1)

    await init_db()

    session_kwargs: dict = {"timeout": TELEGRAM_REQUEST_TIMEOUT}
    if TELEGRAM_PROXY:
        session_kwargs["proxy"] = TELEGRAM_PROXY
        logging.info("Используется прокси для Telegram API (TELEGRAM_PROXY / HTTPS_PROXY)")

    session = AiohttpSession(**session_kwargs)
    # MemoryStorage хранит шаги FSM в памяти (после перезапуска бота сбрасываются)
    dp = Dispatcher(storage=MemoryStorage())
    register_handlers(dp)

    async with Bot(token=BOT_TOKEN, session=session) as bot:
        await _wait_for_telegram(bot)
        logging.info("Бот запущен, ожидаю сообщения…")
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
