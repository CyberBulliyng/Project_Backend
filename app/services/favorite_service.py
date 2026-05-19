from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.favorite_repo import FavoriteRepository

class FavoriteService:
    def __init__(self):
        self.repo = FavoriteRepository()

    async def get_favorites(self, db: AsyncSession, user_id: int):
        """Получить все избранные книги пользователя"""
        favorites = await self.repo.get_by_user(db, user_id)
        return [{
            "id": fav.id,
            "book_id": fav.book_id,
            "title": fav.book.title,
            "author_name": fav.book.author.name if fav.book.author else "Неизвестный автор",
            "price_amount": float(fav.book.price_amount)
        } for fav in favorites]

    async def toggle(self, db: AsyncSession, user_id: int, book_id: int):
        """Добавить или удалить книгу из избранного"""
        await self.repo.toggle(db, user_id, book_id)
        await db.commit()

    async def remove_favorite(self, db: AsyncSession, user_id: int, book_id: int):
        """Удалить книгу из избранного"""
        await self.repo.remove(db, user_id, book_id)
        await db.commit()