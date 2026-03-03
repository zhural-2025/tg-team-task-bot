"""
Основная клавиатура для удобного вызова команд бота.
"""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """
    Создаёт простую клавиатуру с кнопками для основных команд.

    Кнопки отправляют команды:
    - /add
    - /list
    - /list_csv
    """
    keyboard = [
        [
            KeyboardButton(text="/add"),
            KeyboardButton(text="/list"),
        ],
        [
            KeyboardButton(text="/list_csv"),
        ],
    ]

    # resize_keyboard=True — клавиатура подстраивается по высоте под экран.
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
    )

