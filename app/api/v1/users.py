from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import UserRead
from app.models.user import User
from app.models.order import Order, OrderItem
from app.models.library import Library
from app.models.book import Book
from app.services.library_service import LibraryService
from app.services.order_service import OrderService
from app.api.deps import CurrentUser

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserRead)
async def get_current_user_info(
    current_user: CurrentUser
):
    return UserRead.model_validate(current_user)

@router.get("/me/orders")
async def get_my_orders(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    service = OrderService()
    return await service.get_my_orders_data(db, current_user.id)

@router.get("/me/library")
async def get_my_library(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    service = LibraryService()
    return await service.get_user_library(db, current_user.id)

@router.get("/me/balance")
async def get_balance(
    current_user: CurrentUser
):
    return {"balance_rub": float(current_user.balance_kopecks) / 100}

@router.get("/{user_id}", response_model=UserRead)
async def get_user_by_id(
    user_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserRead.model_validate(user)