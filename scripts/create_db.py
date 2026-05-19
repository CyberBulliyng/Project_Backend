# scripts/create_db.py
import sys
import os
import asyncio

# Добавляем корневую папку проекта в PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import engine
from app.models.base import Base   # <-- важно: импортируем Base из ваших моделей

from app.models.user import User
from app.models.book import Book
from app.models.author import Author
from app.models.order import Order, OrderItem
from app.models.cart import CartItem
from app.models.favorite import Favorite
from app.models.balance_transaction import BalanceTransaction   # новая
from app.models.idempotency_record import IdempotencyRecord       # новая
from app.models.library import Library                           # новая

async def create_tables():
    print("🚀 Создаём таблицы в базе данных...")
    async with engine.begin() as conn:
        # Этот метод создаёт ТОЛЬКО отсутствующие таблицы и колонки? Нет,
        # SQLAlchemy create_all создаёт только таблицы, но не добавляет колонки
        # в существующие таблицы. Для новых установок это нормально.
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Все таблицы успешно созданы!")

if __name__ == "__main__":
    asyncio.run(create_tables())