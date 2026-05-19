# app/services/order_service.py
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload, contains_eager
from app.repositories.order_repo import OrderRepository
from app.repositories.cart_repo import CartRepository
from app.repositories.book_repo import BookRepository
from app.services.email_service import send_order_confirmation
from app.utils.state_machine import OrderStateMachine
from app.exceptions import BusinessRuleViolation
from app.models.order import Order, OrderItem
from app.models.balance_transaction import BalanceTransaction
from app.models.idempotency_record import IdempotencyRecord
from app.models.library import Library
from app.models.book import Book
from app.models.user import User
from app.core.security import get_current_user
import secrets


class OrderService:
    def __init__(self):
        self.order_repo = OrderRepository()
        self.cart_repo = CartRepository()
        self.book_repo = BookRepository()

    async def create_from_cart(
        self,
        db: AsyncSession,
        user_id: int,
        idempotency_key: str | None = None
    ):
        if idempotency_key:
            stored = await db.get(IdempotencyRecord, idempotency_key)
            if stored:
                return stored.response_body

        try:
            user_stmt = select(User).where(User.id == user_id).with_for_update()
            user = (await db.execute(user_stmt)).scalar_one()

            cart_items = await self.cart_repo.get_by_user(db, user_id)
            if not cart_items:
                raise BusinessRuleViolation("Корзина пуста")

            total_kopecks = 0
            order_items_data = []
            books_to_update = []

            for cart_item in cart_items:
                book = cart_item.book

                if not book.is_electronic:
                    book_stmt = select(Book).where(Book.id == book.id).with_for_update()
                    book = (await db.execute(book_stmt)).scalar_one()

                if not book.is_electronic and cart_item.quantity > book.stock:
                    raise BusinessRuleViolation(
                        f"Недостаточно книги '{book.title}' на складе"
                    )

                item_total_kopecks = book.price_kopecks * cart_item.quantity
                total_kopecks += item_total_kopecks

                order_items_data.append({
                    "book_id": book.id,
                    "quantity": cart_item.quantity,
                    "price_kopecks_at_purchase": book.price_kopecks,
                    "is_electronic": book.is_electronic,
                })

                if not book.is_electronic:
                    book.stock -= cart_item.quantity
                    books_to_update.append(book)

            if user.balance_kopecks < total_kopecks:
                raise BusinessRuleViolation("Недостаточно средств на счету")

            user.balance_kopecks -= total_kopecks
            balance_tx = BalanceTransaction(
                user_id=user.id,
                amount_kopecks=-total_kopecks,
                type="purchase"
            )
            db.add(balance_tx)

            order = Order(
                user_id=user.id,
                status="pending",
                total_amount=Decimal(total_kopecks) / 100
            )
            db.add(order)
            await db.flush()

            for item in order_items_data:
                order_item = OrderItem(
                    order_id=order.id,
                    book_id=item["book_id"],
                    quantity=item["quantity"],
                    price_at_purchase=Decimal(item["price_kopecks_at_purchase"]) / 100
                )
                db.add(order_item)

                if item["is_electronic"]:
                    library_entry = Library(
                        user_id=user.id,
                        book_id=item["book_id"],
                        download_token=secrets.token_urlsafe(32)
                    )
                    db.add(library_entry)


            for book in books_to_update:
                await db.execute(
                    update(Book)
                    .where(Book.id == book.id)
                    .values(stock=book.stock)
                )

            await self.cart_repo.clear(db, user_id)

            response = {
                "order_id": order.id,
                "status": "created",
                "total_rub": float(order.total_amount)
            }
            if idempotency_key:
                db.add(IdempotencyRecord(
                    key=idempotency_key,
                    response_code=200,
                    response_body=response
                ))

            await db.commit()

        except Exception as e:
            await db.rollback()
            raise

        # Отправка письма (ошибка не влияет на ответ)
        try:
            await send_order_confirmation(user.email, order.id, "created")
        except Exception as e:
            print(f"Email confirmation failed: {e}")

        return response


    async def get_user_orders(self, db: AsyncSession, user_id: int):
        return await self.order_repo.get_user_orders(db, user_id)

    async def change_status(self, db: AsyncSession, order_id: int, new_status: str, current_user=None, is_admin=False):
        order = await self.order_repo.get(db, order_id)
        if not order:
            raise BusinessRuleViolation("Заказ не найден")
        if not is_admin and (not current_user or order.user_id != current_user.id):
            raise BusinessRuleViolation("Нет доступа к заказу")

        fsm = OrderStateMachine(order)
        try:
            method = getattr(fsm, f"to_{new_status.lower()}")
            method()
            order.status = new_status
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise BusinessRuleViolation(f"Невозможно изменить статус: {str(e)}")

        # Отправка письма после успешного обновления статуса
        try:
            user = await db.get(User, order.user_id)
            if user:
                await send_order_confirmation(user.email, order.id, new_status)
        except Exception as e:
            print(f"Email notification failed for order {order.id}: {e}")

    async def get_all_orders(self, db: AsyncSession):
        result = await db.execute(
            select(Order)
            .options(selectinload(Order.items).selectinload(OrderItem.book).contains_eager(Book.author))
            .order_by(Order.created_at.desc())
        )
        return result.scalars().all()

    async def get_my_orders_data(self, db: AsyncSession, user_id: int):
        orders = await self.order_repo.get_user_orders(db, user_id)
        
        result_list = []
        for order in orders:
            items_list = []
            for item in order.items:
                items_list.append({
                    "book_id": item.book_id,
                    "title": item.book.title,
                    "quantity": item.quantity,
                    "price_at_purchase": float(item.price_at_purchase)
                })
            result_list.append({
                "id": order.id,
                "user_id": order.user_id,
                "status": order.status.value if hasattr(order.status, 'value') else order.status,
                "total_amount": float(order.total_amount),
                "items": items_list,
                "created_at": order.created_at.isoformat() if order.created_at else None
            })
        return result_list