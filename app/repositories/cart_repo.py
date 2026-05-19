from sqlalchemy import select, delete, update
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.cart import CartItem
from app.models.book import Book
from .base import BaseRepository

class CartRepository(BaseRepository[CartItem]):
    def __init__(self):
        super().__init__(CartItem)

    async def get_by_user(self, db: AsyncSession, user_id: int):
        result = await db.execute(
            select(CartItem)
            .where(CartItem.user_id == user_id)
            .options(
                selectinload(CartItem.book).joinedload(Book.author)
            )
            .order_by(CartItem.id)
        )
        return result.scalars().all()

    async def update_quantity(self, db: AsyncSession, cart_item_id: int, user_id: int, quantity: int) -> int:
        """Возвращает количество изменённых строк (0 или 1)."""
        stmt = (
            update(CartItem)
            .where(CartItem.id == cart_item_id, CartItem.user_id == user_id)
            .values(quantity=quantity)
        )
        result = await db.execute(stmt)
        return result.rowcount

    async def remove_item(self, db: AsyncSession, cart_item_id: int, user_id: int) -> int:
        """Возвращает количество удалённых строк (0 или 1)."""
        stmt = delete(CartItem).where(
            CartItem.id == cart_item_id,
            CartItem.user_id == user_id
        )
        result = await db.execute(stmt)
        return result.rowcount

    async def clear(self, db: AsyncSession, user_id: int):
        """Удаляет все товары пользователя. Коммит не выполняется."""
        await db.execute(delete(CartItem).where(CartItem.user_id == user_id))