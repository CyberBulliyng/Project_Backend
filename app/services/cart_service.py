# app/services/cart_service.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.cart_repo import CartRepository
from app.repositories.book_repo import BookRepository
from app.exceptions import BusinessRuleViolation
from app.models.cart import CartItem
from decimal import Decimal
from sqlalchemy import delete, update

class CartService:
    def __init__(self):
        self.cart_repo = CartRepository()
        self.book_repo = BookRepository()

    async def get_cart(self, db: AsyncSession, user_id: int):
        items = await self.cart_repo.get_by_user(db, user_id)
        total = Decimal(0)
        cart_items = []
        for item in items:
            book = item.book
            price = Decimal(str(book.price_amount)).quantize(Decimal("0.01"))
            total += price * item.quantity
            cart_items.append({
                "id": item.id,
                "book_id": item.book_id,
                "title": book.title,
                "author_name": book.author.name if book.author else "Неизвестный автор",
                "price_amount": float(price),
                "quantity": item.quantity,
                "stock": book.stock,
                "is_electronic": book.is_electronic,
            })
        return {"items": cart_items, "total": float(total.quantize(Decimal("0.01")))}

    async def add_item(self, db: AsyncSession, user_id: int, book_id: int, quantity: int = 1):
        book = await self.book_repo.get(db, book_id)
        if not book:
            raise BusinessRuleViolation("Книга не найдена")
        # Только для физических книг проверяем stock
        if not book.is_electronic and book.stock < quantity:
            raise BusinessRuleViolation("Недостаточно книг на складе")

        # Проверка дубликата
        result = await db.execute(
            select(CartItem).where(CartItem.user_id == user_id, CartItem.book_id == book_id)
        )
        if result.scalar_one_or_none():
            raise BusinessRuleViolation("Эта книга уже в корзине")

        await self.cart_repo.create(db, {"user_id": user_id, "book_id": book_id, "quantity": quantity})
        await db.commit()

    async def update_quantity(self, db: AsyncSession, user_id: int, cart_item_id: int, quantity: int):
        if quantity <= 0:
            await self.remove_item(db, user_id, cart_item_id)
            return

        # Загружаем элемент корзины с книгой
        cart_item = await self.cart_repo.get(db, cart_item_id)
        if not cart_item or cart_item.user_id != user_id:
            raise BusinessRuleViolation("Товар не найден в корзине")

        book = cart_item.book
        # Для физических книг проверяем остаток
        if not book.is_electronic and quantity > book.stock:
            raise BusinessRuleViolation(f"Недостаточно книг '{book.title}' на складе. Доступно: {book.stock}")

        cart_item.quantity = quantity
        await db.commit()

    async def remove_item(self, db: AsyncSession, user_id: int, cart_item_id: int):
        """Удалить товар из корзины"""
        
        result = await db.execute(
            delete(CartItem)
            .where(CartItem.id == cart_item_id, CartItem.user_id == user_id)
        )
        
        if result.rowcount == 0:
            raise BusinessRuleViolation("Товар не найден в корзине")
        await db.commit()