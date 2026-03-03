import asyncio
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from app.handlers import setup_routers
from app.database.db import init_db


async def main() -> None:
    """
    Точка входа в приложение.
    Здесь настраиваем бота, базу данных и запускаем long polling.
    """

    # Загружаем переменные окружения из файла .env (если он есть рядом с main.py).
    # Файл .env должен содержать строку вида (БЕЗ пробелов вокруг '='):
    # BOT_TOKEN=ВАШ_ТОКЕН_ЗДЕСЬ
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(dotenv_path=env_path, override=True)

    # Получаем токен из переменной окружения BOT_TOKEN.
    token = os.getenv("BOT_TOKEN", "PASTE_YOUR_BOT_TOKEN_HERE")

    if not token or token == "PASTE_YOUR_BOT_TOKEN_HERE":
        # Для новичков: такое исключение поможет не забыть про токен.
        raise RuntimeError(
            "Пожалуйста, укажите токен Telegram-бота в переменной окружения BOT_TOKEN "
            "или в файле .env (строка вида BOT_TOKEN=...)."
        )

    # Создаём объект бота.
    # default=DefaultBotProperties(...) — задаём общие настройки (например, формат разметки).
    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    # Dispatcher отвечает за маршрутизацию (отправку) апдейтов к нужным хендлерам.
    dp = Dispatcher()

    # Настраиваем роутеры (обработчики команд и сообщений) в отдельном модуле.
    setup_routers(dp)

    # Инициализируем базу данных (создаём таблицу tasks, если её ещё нет).
    await init_db()

    # Запускаем бота в режиме long polling — бот будет "слушать" новые сообщения.
    await dp.start_polling(bot)


if __name__ == "__main__":
    # Для асинхронного кода в Python удобно использовать asyncio.run(...)
    asyncio.run(main())

