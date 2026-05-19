# scripts/update_db_schema.py
import asyncio
import sys
import os
from sqlalchemy import text

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.core.database import engine
from app.models.base import Base
from app.models.user import User
from app.models.book import Book
from app.models.balance_transaction import BalanceTransaction
from app.models.idempotency_record import IdempotencyRecord
from app.models.library import Library

async def update_schema():
    async with engine.begin() as conn:
        # 1. Создаём новые таблицы (если их нет)
        await conn.run_sync(Base.metadata.create_all)

        # 2. Добавляем колонку balance_kopecks в users
        result = await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name='users' AND column_name='balance_kopecks'"
        ))
        if not result.fetchone():
            await conn.execute(text(
                "ALTER TABLE users ADD COLUMN balance_kopecks INTEGER DEFAULT 0"
            ))
            print("➕ Добавлена колонка balance_kopecks в users")

        # 3. Добавляем колонки в books
        # price_kopecks
        result = await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name='books' AND column_name='price_kopecks'"
        ))
        if not result.fetchone():
            await conn.execute(text(
                "ALTER TABLE books ADD COLUMN price_kopecks INTEGER"
            ))
            # Конвертируем существующие рубли в копейки (price_amount)
            await conn.execute(text(
                "UPDATE books SET price_kopecks = CAST(price_amount * 100 AS INTEGER)"
            ))
            print("➕ Добавлена колонка price_kopecks в books и заполнена")

        # is_electronic
        result = await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name='books' AND column_name='is_electronic'"
        ))
        if not result.fetchone():
            await conn.execute(text(
                "ALTER TABLE books ADD COLUMN is_electronic BOOLEAN DEFAULT FALSE"
            ))
            print("➕ Добавлена колонка is_electronic в books")

        # 4. Убедимся, что все новые таблицы созданы (create_all уже сделал, но повтор не повредит)
        print("✅ Схема обновлена")

if __name__ == "__main__":
    asyncio.run(update_schema())