from aiogram import Dispatcher

from bot.handlers import start, tasks


def register_handlers(dp: Dispatcher) -> None:
    """Подключает все роутеры к диспетчеру."""
    dp.include_router(start.router)
    dp.include_router(tasks.router)
