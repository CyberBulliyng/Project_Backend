from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.core.cache import cache_delete_pattern
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.book_service import BookService
from app.models.book import Book
from app.services.user_service import UserService
from app.services.order_service import OrderService
from app.schemas.order import OrderRead, OrderStatusUpdate
from app.schemas.book import BookCreate, BookRead
from app.schemas.user import UserRead, RoleUpdate
from app.models.user import User, UserRole
from app.models.order import Order
from pydantic import BaseModel
from typing import Annotated
from app.api.deps import CurrentUser


router = APIRouter(prefix="/admin", tags=["admin"])


class BalanceChange(BaseModel):
    user_id: int
    amount_rub: float

async def require_admin(current_user: CurrentUser):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return current_user

async def require_employee_or_admin(current_user: CurrentUser):
    if current_user.role not in (UserRole.ADMIN, UserRole.EMPLOYEE):
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return current_user

AdminUser = Annotated[User, Depends(require_admin)]
EmployeeOrAdminUser = Annotated[User, Depends(require_employee_or_admin)]

@router.get("/users", response_model=list[UserRead])
async def get_all_users(
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):
    service = UserService()
    return await service.get_all_users(db)

@router.get("/orders")
async def get_all_orders(
    _: EmployeeOrAdminUser,
    db: AsyncSession = Depends(get_db)
):
    service = OrderService()
    
    #result = await db.execute(select(Order).order_by(Order.created_at.desc()))
    #orders = result.scalars().all()

    return await service.get_all_orders(db)

@router.patch("/orders/{order_id}/status")
async def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    current_user: EmployeeOrAdminUser,
    db: AsyncSession = Depends(get_db)
):
    """Изменить статус заказ. Возможные варианты состояний: pending, processing, shipped, delivered, cancelled"""
    service = OrderService()
    await service.change_status(db, order_id, status_update.status, None, is_admin=True)
    return {"message": "Статус заказа обновлён"}


@router.patch("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    role_update: RoleUpdate,
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):
    """Изменить роль пользователя. Возможные варианты состояний: admin, employee, customer"""
    new_role = role_update.role.value 
    if new_role not in [r.value for r in UserRole]:
        raise HTTPException(status_code=400, detail="Недопустимая роль")

    await UserService().update_role(db, user_id, new_role)
    # stmt = update(User).where(User.id == user_id).values(role=new_role)
    # await db.execute(stmt)
    # await db.commit()
    return {"message": "Роль обновлена"}

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):

    await UserService().delete_user(db, user_id)
    # result = await db.execute(select(User).where(User.id == user_id))
    # user = result.scalar_one_or_none()
    # if not user:
    #     raise HTTPException(status_code=404, detail="Пользователь не найден")

    # try:
    #     await db.delete(user)
    #     await db.commit()
    # except IntegrityError as e:
    #     await db.rollback()
    #     raise HTTPException(status_code=400, detail="Невозможно удалить пользователя: есть связанные данные (заказы, транзакции и т.д.)")

    return {"message": "Пользователь удалён"}

@router.post("/books", response_model=BookRead)
async def admin_create_book(
    book_in: BookCreate,
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):
    service = BookService()
    return await service.create(db, book_in)

@router.put("/books/{book_id}")
async def admin_update_book(
    book_id: int,
    book_in: BookCreate,
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):

    
    await BookService().update_book(db, book_id, book_in)
    # data = book_in.model_dump(exclude={"price_rub"})
    # data["price_kopecks"] = int(book_in.price_rub * 100)

    # stmt = update(Book).where(Book.id == book_id).values(**data)
    # await db.execute(stmt)
    # await db.commit()

    # await cache_delete_pattern("books:*")
    return {"message": "Книга обновлена"}

@router.delete("/books/{book_id}")
async def admin_delete_book(
    book_id: int,
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):
    await BookService().delete_book(db, book_id)
    # stmt = delete(Book).where(Book.id == book_id)
    # await db.execute(stmt)
    # await db.commit()

    # await cache_delete_pattern("books:*")
    return {"message": "Книга удалена"}
    

@router.post("/balance")
async def change_balance(
    data: BalanceChange,
    _: AdminUser,
    db: AsyncSession = Depends(get_db)
):

    stmt = select(User).where(User.id == data.user_id).with_for_update()
    user = (await db.execute(stmt)).scalar_one()
    delta_kop = int(data.amount_rub * 100)
    user.balance_kopecks += delta_kop

    from app.models.balance_transaction import BalanceTransaction
    tx = BalanceTransaction(
        user_id=user.id,
        amount_kopecks=delta_kop,
        type="admin_deposit"
    )
    db.add(tx)
    await db.commit()
    return {"balance_rub": float(user.balance_kopecks) / 100}