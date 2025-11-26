"""
Скрипт для генерации демо-данных о продажах.
Запуск: gi
"""

import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Добавляем корень проекта в путь
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import get_connection, init_database

# Демо-данные для товаров
PRODUCTS = [
    ("iPhone 15 Pro", "Электроника", 89990),
    ("MacBook Air M2", "Электроника", 129990),
    ("AirPods Pro", "Электроника", 24990),
    ("iPad Air", "Электроника", 69990),
    ("Apple Watch Ultra", "Электроника", 79990),
    ("Samsung Galaxy S24", "Электроника", 74990),
    ("Sony WH-1000XM5", "Электроника", 34990),
    ("Кофемашина DeLonghi", "Бытовая техника", 45990),
    ("Пылесос Dyson V15", "Бытовая техника", 59990),
    ("Блендер Vitamix", "Бытовая техника", 39990),
    ("Кроссовки Nike Air Max", "Одежда", 12990),
    ("Куртка The North Face", "Одежда", 19990),
    ("Джинсы Levi's 501", "Одежда", 8990),
    ("Футболка Uniqlo", "Одежда", 1990),
    ("Рюкзак Samsonite", "Аксессуары", 14990),
]

# Демо-данные для клиентов
CUSTOMERS = [
    ("Иван Петров", "ivan.petrov@email.com"),
    ("Мария Сидорова", "maria.sidorova@email.com"),
    ("Алексей Козлов", "alexey.kozlov@email.com"),
    ("Елена Новикова", "elena.novikova@email.com"),
    ("Дмитрий Морозов", "dmitry.morozov@email.com"),
    ("Анна Волкова", "anna.volkova@email.com"),
    ("Сергей Лебедев", "sergey.lebedev@email.com"),
    ("Ольга Соколова", "olga.sokolova@email.com"),
    ("Андрей Попов", "andrey.popov@email.com"),
    ("Наталья Кузнецова", "natalia.kuznetsova@email.com"),
    ("Михаил Васильев", "mikhail.vasiliev@email.com"),
    ("Татьяна Павлова", "tatiana.pavlova@email.com"),
    ("Владимир Семёнов", "vladimir.semenov@email.com"),
    ("Екатерина Голубева", "ekaterina.golubeva@email.com"),
    ("Николай Виноградов", "nikolay.vinogradov@email.com"),
]


def seed_products(cursor) -> list[int]:
    """Добавляет товары и возвращает их ID."""
    product_ids = []
    for name, category, price in PRODUCTS:
        cursor.execute(
            "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
            (name, category, price)
        )
        product_ids.append(cursor.lastrowid)
    return product_ids


def seed_customers(cursor) -> list[int]:
    """Добавляет клиентов и возвращает их ID."""
    customer_ids = []
    for name, email in CUSTOMERS:
        cursor.execute(
            "INSERT INTO customers (name, email) VALUES (?, ?)",
            (name, email)
        )
        customer_ids.append(cursor.lastrowid)
    return customer_ids


def seed_sales(cursor, product_ids: list[int], customer_ids: list[int], num_sales: int = 1000):
    """Генерирует продажи за последние 30 дней."""
    today = datetime.now().date()
    
    # Получаем цены товаров
    cursor.execute("SELECT id, price FROM products")
    prices = {row[0]: row[1] for row in cursor.fetchall()}
    
    for _ in range(num_sales):
        product_id = random.choice(product_ids)
        customer_id = random.choice(customer_ids)
        quantity = random.randint(1, 5)
        
        # Случайная дата за последние 30 дней
        days_ago = random.randint(0, 30)
        sale_date = today - timedelta(days=days_ago)
        
        # Рассчитываем сумму с возможной скидкой
        base_amount = prices[product_id] * quantity
        discount = random.choice([0, 0, 0, 0.05, 0.1, 0.15])  # Иногда скидка
        amount = round(base_amount * (1 - discount), 2)
        
        cursor.execute(
            """INSERT INTO sales (product_id, customer_id, quantity, amount, sale_date)
               VALUES (?, ?, ?, ?, ?)""",
            (product_id, customer_id, quantity, amount, sale_date.isoformat())
        )


def clear_database(cursor):
    """Очищает все таблицы."""
    cursor.execute("DELETE FROM sales")
    cursor.execute("DELETE FROM customers")
    cursor.execute("DELETE FROM products")


def main():
    print("🗄️  Инициализация базы данных...")
    init_database()
    
    conn = get_connection()
    cursor = conn.cursor()
    
    print("🧹 Очистка существующих данных...")
    clear_database(cursor)
    
    print("📦 Добавление товаров...")
    product_ids = seed_products(cursor)
    print(f"   Добавлено {len(product_ids)} товаров")
    
    print("👥 Добавление клиентов...")
    customer_ids = seed_customers(cursor)
    print(f"   Добавлено {len(customer_ids)} клиентов")
    
    print("💰 Генерация продаж...")
    seed_sales(cursor, product_ids, customer_ids, num_sales=1000)
    print("   Добавлено 1000 продаж за последние 30 дней")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Демо-данные успешно созданы!")
    print("\nПримеры запросов для проверки:")
    print("  - Статистика за вчера")
    print("  - Топ-5 товаров по выручке")
    print("  - Продажи по категориям")


if __name__ == "__main__":
    main()

