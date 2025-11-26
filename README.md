# MCP SQL Analytics

MCP-сервер для SQL-аналитики, позволяющий Claude Desktop выполнять запросы к базе данных на естественном языке.

## Архитектура

```
Claude Desktop <--MCP Protocol--> MCP Server (Python) <--SQL--> SQLite
```

## Быстрый старт

### 1. Установка зависимостей

```bash
cd /Users/User/Documents/Projects/interview_prep/mcp-analytics
pip install -r requirements.txt
```

### 2. Генерация демо-данных

```bash
python -m scripts.seed_data
```

Это создаст базу данных `data/analytics.db` с:
- 15 товаров в 4 категориях
- 15 клиентов
- 1000 продаж за последние 30 дней

### 3. Настройка Claude Desktop

Откройте конфигурацию Claude Desktop:

```bash
# macOS
open ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

Добавьте MCP-сервер:

```json
{
  "mcpServers": {
    "sql-analytics": {
      "command": "/Users/User/miniconda3/bin/python",
      "args": ["-m", "src.server"],
      "cwd": "/Users/User/Documents/Projects/interview_prep/mcp-analytics"
    }
  }
}
```

### 4. Перезапуск Claude Desktop

Закройте и откройте Claude Desktop заново. В интерфейсе должен появиться индикатор подключённого MCP-сервера.

## Доступные инструменты

| Инструмент | Описание |
|------------|----------|
| `execute_query` | Выполняет SQL SELECT-запрос |
| `get_schema` | Показывает структуру таблицы |
| `list_tables` | Список всех таблиц |

## Схема базы данных

### products
| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER | Первичный ключ |
| name | TEXT | Название товара |
| category | TEXT | Категория |
| price | REAL | Цена |

### customers
| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER | Первичный ключ |
| name | TEXT | Имя клиента |
| email | TEXT | Email (уникальный) |

### sales
| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER | Первичный ключ |
| product_id | INTEGER | FK → products |
| customer_id | INTEGER | FK → customers |
| quantity | INTEGER | Количество |
| amount | REAL | Сумма продажи |
| sale_date | DATE | Дата продажи |

## Примеры запросов в Claude

После настройки вы можете писать в Claude:

- **"Дай статистику по продажам за вчера"**
- **"Топ-5 товаров по выручке за последнюю неделю"**
- **"Сколько продаж было в категории Электроника?"**
- **"Покажи структуру таблицы sales"**
- **"Какие таблицы есть в базе?"**
- **"Средний чек за последние 7 дней"**

## Тестирование сервера вручную

Проверить работу сервера без Claude Desktop:

```bash
# Запуск сервера (он ждёт ввода через stdin)
python -m src.server
```

## Безопасность

- Разрешены только `SELECT`-запросы
- Запрещены: `DROP`, `DELETE`, `INSERT`, `UPDATE`, `ALTER`, `CREATE`, `TRUNCATE`

## Структура проекта

```
mcp-analytics/
├── src/
│   ├── __init__.py
│   ├── server.py      # MCP сервер
│   └── database.py    # Работа с SQLite
├── scripts/
│   └── seed_data.py   # Генерация демо-данных
├── data/
│   └── analytics.db   # SQLite база (создаётся автоматически)
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Требования

- Python 3.10+
- mcp >= 1.0.0

