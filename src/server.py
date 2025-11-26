"""
MCP Server для SQL-аналитики.
Предоставляет инструменты для выполнения SQL-запросов через Claude Desktop.
"""

import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .database import execute_query, get_table_schema, list_tables, init_database

# Создаём MCP сервер
server = Server("sql-analytics")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Возвращает список доступных инструментов."""
    return [
        Tool(
            name="execute_query",
            description="""Выполняет SQL SELECT-запрос к базе данных аналитики.
            
База содержит таблицы:
- products (id, name, category, price) — товары
- customers (id, name, email) — клиенты  
- sales (id, product_id, customer_id, quantity, amount, sale_date) — продажи

Примеры запросов:
- Продажи за вчера: SELECT * FROM sales WHERE sale_date = date('now', '-1 day')
- Топ товаров по выручке: SELECT p.name, SUM(s.amount) as revenue FROM sales s JOIN products p ON s.product_id = p.id GROUP BY p.id ORDER BY revenue DESC LIMIT 5
- Статистика по категориям: SELECT p.category, COUNT(*) as count, SUM(s.amount) as total FROM sales s JOIN products p ON s.product_id = p.id GROUP BY p.category

Разрешены только SELECT-запросы для безопасности.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "SQL SELECT-запрос для выполнения"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_schema",
            description="Возвращает структуру указанной таблицы (колонки, типы данных, ключи).",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Имя таблицы (products, customers, sales)"
                    }
                },
                "required": ["table_name"]
            }
        ),
        Tool(
            name="list_tables",
            description="Возвращает список всех таблиц в базе данных.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Обрабатывает вызов инструмента."""
    
    try:
        if name == "execute_query":
            query = arguments.get("query", "")
            if not query:
                return [TextContent(
                    type="text",
                    text="Ошибка: не указан SQL-запрос"
                )]
            
            results = execute_query(query)
            
            if not results:
                return [TextContent(
                    type="text",
                    text="Запрос выполнен успешно. Результатов не найдено."
                )]
            
            # Форматируем результат
            output = f"Найдено записей: {len(results)}\n\n"
            output += json.dumps(results, ensure_ascii=False, indent=2)
            
            return [TextContent(type="text", text=output)]
        
        elif name == "get_schema":
            table_name = arguments.get("table_name", "")
            if not table_name:
                return [TextContent(
                    type="text",
                    text="Ошибка: не указано имя таблицы"
                )]
            
            schema = get_table_schema(table_name)
            
            output = f"Схема таблицы '{table_name}':\n\n"
            output += json.dumps(schema, ensure_ascii=False, indent=2)
            
            return [TextContent(type="text", text=output)]
        
        elif name == "list_tables":
            tables = list_tables()
            
            output = "Таблицы в базе данных:\n\n"
            for table in tables:
                output += f"- {table}\n"
            
            return [TextContent(type="text", text=output)]
        
        else:
            return [TextContent(
                type="text",
                text=f"Неизвестный инструмент: {name}"
            )]
    
    except ValueError as e:
        return [TextContent(
            type="text",
            text=f"Ошибка: {str(e)}"
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Ошибка выполнения: {str(e)}"
        )]


async def run_server():
    """Запускает MCP сервер."""
    # Инициализируем БД при старте
    init_database()
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


def main():
    """Точка входа."""
    import asyncio
    asyncio.run(run_server())


if __name__ == "__main__":
    main()

