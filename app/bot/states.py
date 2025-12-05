"""
Состояния FSM для Telegram-бота
"""
from aiogram.fsm.state import State, StatesGroup


class AddItemStates(StatesGroup):
    """Состояния для процесса добавления товара"""
    waiting_for_image = State()
    waiting_for_article = State()

