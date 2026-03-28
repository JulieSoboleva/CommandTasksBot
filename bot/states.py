"""
Состояния FSM (пошаговые диалоги с пользователем).
"""
from aiogram.fsm.state import State, StatesGroup


class AddTaskStates(StatesGroup):
    """Ожидание текста задачи после команды /add без аргументов."""

    waiting_text = State()
