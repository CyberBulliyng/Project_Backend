#app/api/v1/favorites.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.favorite_service import FavoriteService
from app.models.user import User

router = APIRouter(prefix="/favorites", tags=["favorites"])

@router.post("/{book_id}")
async def toggle_favorite(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Добавить или удалить книгу из избранного"""
    service = FavoriteService()
    await service.toggle(db, current_user.id, book_id)
    return {"message": "ok"} 

@router.delete("/{book_id}")
async def remove_favorite(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Удалить книгу из избранного"""
    service = FavoriteService()
    await service.remove_favorite(db, current_user.id, book_id)
    return {"message": "Книга удалена из избранного"}

@router.get("/")
async def get_favorites(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить все избранные книги пользователя"""
    service = FavoriteService()
    return await service.get_favorites(db, current_user.id)