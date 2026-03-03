"""
Регистрация всех роутеров (обработчиков) бота.
"""

from aiogram import Dispatcher

from .commands import router as commands_router


def setup_routers(dp: Dispatcher) -> None:
    """
    Подключает все роутеры к диспетчеру.

    Если хендлеров станет много, можно добавить новые роутеры,
    например: tasks_router, admin_router и т.д.
    """
    dp.include_router(commands_router)

