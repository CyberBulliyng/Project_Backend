import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import select, update
from app.core.database import AsyncSessionLocal as async_session_maker
from app.models.user import User, UserRole
from app.core.security import get_password_hash

async def create_admin(email: str, password: str, full_name: str):
    async with async_session_maker() as db:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            await db.execute(update(User).where(User.id == user.id).values(role=UserRole.ADMIN))
            print(f"Пользователь {email} теперь администратор")
        else:
            hashed = get_password_hash(password)
            new_user = User(
                email=email,
                full_name=full_name,
                hashed_password=hashed,
                role=UserRole.ADMIN,
                balance_kopecks=100000  # 1000 рублей
            )
            db.add(new_user)
            print(f"Администратор {email} создан")
        await db.commit()

if __name__ == "__main__":
    asyncio.run(create_admin("admin@example.com", "admin123", "Admin"))