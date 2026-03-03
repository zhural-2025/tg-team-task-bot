"""
Обработчики основных команд бота:
- /start
- /add
- /list
- /list_csv
"""

import csv
import io
from typing import List, Tuple, Set

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import BufferedInputFile, Message

from app.database.db import add_task, get_all_tasks
from app.keyboards.main import get_main_keyboard

# Router — это "контейнер" для хендлеров.
router = Router(name="main_commands")

# Простейшее "состояние" по пользователям:
# сюда будем запоминать ID тех, кто нажал /add без текста
# и ждём от них следующий текст как задачу.
pending_add_users: Set[int] = set()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """
    /start — приветственное сообщение.
    """
    user_name = message.from_user.full_name

    text = (
        f"Привет, <b>{user_name}</b>!\n\n"
        "Это простой бот для командной работы и ведения общего списка задач.\n\n"
        "Доступные команды:\n"
        "• /add &lt;текст задачи&gt; — добавить задачу\n"
        "• /list — показать все задачи\n"
        "• /list_csv — получить задачи файлом CSV\n\n"
        "Можешь пользоваться кнопками внизу или вводить команды вручную."
    )

    await message.answer(text, reply_markup=get_main_keyboard())


@router.message(Command("add"))
async def cmd_add(message: Message) -> None:
    """
    /add — добавление задачи.

    Есть два варианта использования:
    1) Одним сообщением: `/add купить молоко`
    2) Через кнопку: нажимаем `/add`, затем отправляем текст задачи
    отдельным сообщением — бот его запомнит.
    """
    user_id = message.from_user.id if message.from_user else None

    # message.text содержит весь текст сообщения, включая команду.
    if not message.text:
        await message.answer("Пожалуйста, отправьте текст задачи одним сообщением.")
        return

    # Отделим команду от остального текста.
    parts = message.text.split(maxsplit=1)

    # Если пользователь отправил только "/add" (как при нажатии кнопки),
    # запоминаем, что для этого пользователя ждём следующий текст как задачу.
    if len(parts) < 2 or not parts[1].strip():
        if user_id is not None:
            pending_add_users.add(user_id)
        await message.answer(
            "Отправь текст задачи отдельным сообщением.\n\n"
            "Например: <code>купить молоко</code>"
        )
        return

    task_text = parts[1].strip()

    # Получаем имя пользователя: сначала username, если есть, иначе полное имя.
    if message.from_user:
        username = (
            f"@{message.from_user.username}"
            if message.from_user.username
            else message.from_user.full_name
        )
    else:
        username = "Unknown"

    # Сохраняем задачу в базу данных.
    await add_task(task_text, username)

    await message.answer("Задача сохранена ✅")


@router.message(
    # Обрабатываем только сообщения от пользователей,
    # которые раньше отправили /add без текста.
    F.from_user.id.in_(pending_add_users),
    # Игнорируем сообщения, которые начинаются с команды (/...).
    ~F.text.startswith("/"),
)
async def handle_plain_task_text(message: Message) -> None:
    """
    Обработка текста задачи, если до этого пользователь нажал /add без текста.

    Логика:
    - пользователь нажал кнопку /add (бот добавил его ID в pending_add_users);
    - следующее его сообщение без команды считается задачей.
    """
    if not message.text or not message.from_user:
        return

    task_text = message.text.strip()
    if not task_text:
        return

    username = (
        f"@{message.from_user.username}"
        if message.from_user.username
        else message.from_user.full_name
    )

    await add_task(task_text, username)
    pending_add_users.discard(message.from_user.id)

    await message.answer("Задача сохранена ✅")


@router.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """
    /list — вывод всех задач в текстовом виде.
    """
    tasks: List[Tuple[int, str, str, str]] = await get_all_tasks()

    if not tasks:
        await message.answer("Список задач пуст. Добавьте первую задачу командой /add.")
        return

    lines = ["<b>Текущие задачи:</b>"]
    for task_id, text, user, created_at in tasks:
        # Каждую задачу выведем в отдельной строке.
        lines.append(f"{task_id}. {text} (от {user}, {created_at})")

    await message.answer("\n".join(lines))


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """
    /list_csv — отправка CSV-файла со всеми задачами.
    """
    tasks: List[Tuple[int, str, str, str]] = await get_all_tasks()

    if not tasks:
        await message.answer("Список задач пуст, CSV-файл формировать не из чего.")
        return

    # Используем StringIO как "файлик в памяти".
    # newline="" помогает корректно формировать строки CSV.
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=";")

    # Заголовки столбцов.
    writer.writerow(["id", "text", "user", "created_at"])

    # Строки с данными.
    for row in tasks:
        writer.writerow(row)

    csv_text = output.getvalue()
    output.close()

    # Преобразуем текст в байты для отправки как файл.
    # Используем utf-8-sig: в начало файла добавляется BOM,
    # чтобы Excel на Windows правильно распознал русские буквы.
    csv_bytes = csv_text.encode("utf-8-sig")
    document = BufferedInputFile(csv_bytes, filename="tasks.csv")

    await message.answer_document(
        document=document,
        caption="Список задач в формате CSV.",
    )

