"""
Асинхронная работа с SQLite: создание таблицы и операции с задачами.
"""
from datetime import datetime, timezone

import aiosqlite

from bot.database.connection import DATABASE_PATH


async def init_db() -> None:
    """Создаёт таблицу tasks, если её ещё нет."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        await db.commit()


async def add_task(text: str, user_label: str) -> int:
    """Добавляет задачу; возвращает id новой строки."""
    created_at = datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
            (text.strip(), user_label, created_at),
        )
        await db.commit()
        return int(cursor.lastrowid)


async def get_all_tasks() -> list[tuple[int, str, str, str]]:
    """Все задачи: (id, text, user, created_at) по возрастанию id."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
        ) as cursor:
            rows = await cursor.fetchall()
            return [
                (int(r["id"]), str(r["text"]), str(r["user"]), str(r["created_at"]))
                for r in rows
            ]
