"""
Простая работа с базой данных SQLite для хранения задач.

Таблица tasks:
- id         INTEGER PRIMARY KEY AUTOINCREMENT
- text       TEXT          — текст задачи
- user       TEXT          — username или полное имя пользователя
- created_at TEXT          — дата и время создания в текстовом формате
"""

import asyncio
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

# Имя файла базы данных (будет лежать в корне проекта).
DB_PATH = Path(__file__).resolve().parent.parent.parent / "tasks.db"


def _get_connection() -> sqlite3.Connection:
    """
    Создаёт подключение к базе данных.

    check_same_thread=False позволяет использовать одно и то же подключение
    из разных потоков. В нашем случае это нужно для работы через asyncio.to_thread.
    """
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    # Чтобы получать строки в виде кортежей, оставим row_factory по умолчанию.
    return conn


async def init_db() -> None:
    """
    Асинхронная обёртка для инициализации базы данных.
    Создаёт таблицу tasks, если она ещё не существует.
    """

    def _init() -> None:
        conn = _get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    user TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    # Выполняем блокирующую работу с sqlite в отдельном потоке,
    # чтобы не "тормозить" обработку других сообщений.
    await asyncio.to_thread(_init)


async def add_task(text: str, user: str) -> None:
    """
    Добавляет новую задачу в таблицу tasks.

    :param text: текст задачи
    :param user: имя пользователя (username или полное имя)
    """

    def _add() -> None:
        conn = _get_connection()
        try:
            cursor = conn.cursor()
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
                (text, user, created_at),
            )
            conn.commit()
        finally:
            conn.close()

    await asyncio.to_thread(_add)


async def get_all_tasks() -> List[Tuple[int, str, str, str]]:
    """
    Возвращает все задачи из таблицы tasks.

    :return: список кортежей (id, text, user, created_at)
    """

    def _get() -> List[Tuple[int, str, str, str]]:
        conn = _get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
            )
            rows: List[Tuple[int, str, str, str]] = cursor.fetchall()
            return rows
        finally:
            conn.close()

    return await asyncio.to_thread(_get)

