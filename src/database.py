"""
Модуль для работы с SQLite базой данных.
"""

import sqlite3
from pathlib import Path
from typing import Any

# Путь к базе данных
DB_PATH = Path(__file__).parent.parent / "data" / "analytics.db"


def get_connection() -> sqlite3.Connection:
    """Создаёт подключение к базе данных."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_database() -> None:
    """Инициализирует схему базы данных."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Таблица товаров
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)
    
    # Таблица клиентов
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)
    
    # Таблица продаж
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            amount REAL NOT NULL,
            sale_date DATE NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)
    
    conn.commit()
    conn.close()


def execute_query(query: str) -> list[dict[str, Any]]:
    """
    Выполняет SQL-запрос и возвращает результат.
    Разрешены только SELECT-запросы для безопасности.
    """
    query_upper = query.strip().upper()
    
    # Проверка на безопасность - только SELECT
    if not query_upper.startswith("SELECT"):
        raise ValueError("Разрешены только SELECT-запросы для безопасности")
    
    # Запрещённые операции
    forbidden = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "CREATE", "TRUNCATE"]
    for word in forbidden:
        if word in query_upper:
            raise ValueError(f"Операция {word} запрещена")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        # Преобразуем Row объекты в словари
        result = [dict(row) for row in rows]
        return result
    finally:
        conn.close()


def get_table_schema(table_name: str) -> list[dict[str, Any]]:
    """Возвращает схему указанной таблицы."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        if not columns:
            raise ValueError(f"Таблица '{table_name}' не найдена")
        
        return [
            {
                "column_id": col["cid"],
                "name": col["name"],
                "type": col["type"],
                "not_null": bool(col["notnull"]),
                "default_value": col["dflt_value"],
                "is_primary_key": bool(col["pk"])
            }
            for col in columns
        ]
    finally:
        conn.close()


def list_tables() -> list[str]:
    """Возвращает список всех таблиц в базе данных."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        tables = cursor.fetchall()
        return [table["name"] for table in tables]
    finally:
        conn.close()

