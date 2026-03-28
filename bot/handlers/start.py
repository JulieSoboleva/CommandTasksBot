"""
Команда /start — приветствие и краткая справка.
"""
from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

router = Router(name="start")


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    # Сбрасываем незавершённый сценарий (например, ввод задачи по шагам)
    await state.clear()
    await message.answer(
        "Привет! Я бот для общего списка задач.\n\n"
        "Доступные команды:\n"
        "/add текст — добавить задачу в одной строке;\n"
        "/add — затем отдельным сообщением описать задачу (отмена: /cancel)\n"
        "/list — показать все задачи\n"
        "/list_csv — получить список задач файлом CSV"
    )
