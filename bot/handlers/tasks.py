"""
Команды /add, /list, /list_csv — работа со списком задач и выгрузка в CSV.
Второй сценарий /add: без текста в строке команды бот ждёт следующее сообщение с текстом задачи.
"""
import csv
import io

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, Message

from bot.database.repository import add_task, get_all_tasks
from bot.states import AddTaskStates

router = Router(name="tasks")


def _user_label(message: Message) -> str:
    """Имя для колонки user: username или id, если username нет."""
    user = message.from_user
    if user is None:
        return "unknown"
    if user.username:
        return f"@{user.username}"
    return str(user.id)


@router.message(Command("add"))
async def cmd_add(
    message: Message,
    command: CommandObject,
    state: FSMContext,
) -> None:
    # Сценарий 1: текст сразу в строке /add …
    if command.args and command.args.strip():
        await state.clear()
        task_id = await add_task(command.args, _user_label(message))
        await message.answer(f"Задача добавлена (id: {task_id}).")
        return
    # Сценарий 2: просим следующее сообщение с текстом задачи
    await state.set_state(AddTaskStates.waiting_text)
    await message.answer(
        "Напишите текст задачи следующим сообщением.\n"
        "Отмена: /cancel"
    )


@router.message(Command("cancel"), AddTaskStates.waiting_text)
async def cmd_cancel_add(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Добавление задачи отменено.")


@router.message(AddTaskStates.waiting_text, ~F.text)
async def process_add_task_not_text(message: Message) -> None:
    await message.answer("Нужен текст задачи. Напишите сообщением или /cancel.")


@router.message(AddTaskStates.waiting_text, F.text)
async def process_add_task_reply(message: Message, state: FSMContext) -> None:
    text = message.text.strip()
    if not text:
        await message.answer("Текст пустой. Напишите задачу или отправьте /cancel.")
        return
    if text.startswith("/"):
        await message.answer(
            "Похоже на команду. Опишите задачу обычным текстом или нажмите /cancel."
        )
        return
    task_id = await add_task(text, _user_label(message))
    await state.clear()
    await message.answer(f"Задача добавлена (id: {task_id}).")


@router.message(Command("list"))
async def cmd_list(message: Message, state: FSMContext) -> None:
    await state.clear()
    rows = await get_all_tasks()
    if not rows:
        await message.answer("Пока нет ни одной задачи. Добавьте через /add.")
        return
    lines = []
    for tid, text, user, created_at in rows:
        lines.append(f"{tid}. {text}\n   ({user}, {created_at})")
    await message.answer("\n\n".join(lines))


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message, state: FSMContext) -> None:
    await state.clear()
    rows = await get_all_tasks()
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "text", "user", "created_at"])
    for row in rows:
        writer.writerow(row)
    # UTF-8 с BOM — Excel в Windows часто ожидает такую кодировку
    data = buffer.getvalue().encode("utf-8-sig")
    file = BufferedInputFile(data, filename="tasks.csv")
    await message.answer_document(
        file,
        caption="Экспорт всех задач в CSV.",
    )
