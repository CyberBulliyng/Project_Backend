from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload, joinedload, contains_eager
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.favorite import Favorite
from app.models.book import Book
from .base import BaseRepository

class FavoriteRepository(BaseRepository[Favorite]):
    def __init__(self):
        super().__init__(Favorite)

    async def get_by_user(self, db: AsyncSession, user_id: int):
        """Получить все избранное пользователя с загрузкой книги и автора"""
        result = await db.execute(
            select(Favorite)
            .where(Favorite.user_id == user_id)
            .options(
                selectinload(Favorite.book).selectinload(Book.author)
            )
        )
        return result.scalars().all()

    async def toggle(self, db: AsyncSession, user_id: int, book_id: int):
        result = await db.execute(
            select(Favorite).where(Favorite.user_id == user_id, Favorite.book_id == book_id)
        )
        existing = result.scalar_one_or_none()

        if existing:
            await db.delete(existing)
        else:
            db.add(Favorite(user_id=user_id, book_id=book_id))

    async def remove(self, db: AsyncSession, user_id: int, book_id: int):
        """Удалить книгу из избранного"""
        stmt = delete(Favorite).where(
            Favorite.user_id == user_id,
            Favorite.book_id == book_id
        )
        await db.execute(stmt)