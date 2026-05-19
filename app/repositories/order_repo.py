from sqlalchemy import select
from sqlalchemy.orm import selectinload, contains_eager
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.order import Order, OrderItem
from app.models.book import Book
from .base import BaseRepository

class OrderRepository(BaseRepository[Order]):
    def __init__(self):
        super().__init__(Order)

    async def get_user_orders(self, db: AsyncSession, user_id: int):
        result = await db.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .options(
                selectinload(Order.items)
                .selectinload(OrderItem.book)
                .contains_eager(Book.author)
            )
            .order_by(Order.created_at.desc())
        )
        return result.scalars().all()