#app/api/v1/cart.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.cart_service import CartService
from app.schemas.cart import CartItemAdd, CartRead, CartItemUpdate
from app.models.user import User

router = APIRouter(prefix="/cart", tags=["cart"])

@router.get("/", response_model=CartRead)
async def get_cart(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = CartService()
    return await service.get_cart(db, current_user.id)

@router.post("/items", response_model=dict)
async def add_to_cart(
    item: CartItemAdd,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = CartService()
    await service.add_item(db, current_user.id, item.book_id, item.quantity)
    return {"message": "Книга добавлена в корзину"}

@router.patch("/items/{item_id}")
async def update_cart_item(
    item_id: int,
    update_data: CartItemUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = CartService()
    await service.update_quantity(db, current_user.id, item_id, update_data.quantity)
    return {"message": "Количество обновлено"}

@router.delete("/items/{item_id}")
async def remove_from_cart(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    service = CartService()
    await service.remove_item(db, current_user.id, item_id)
    return {"message": "Книга удалена из корзины"}