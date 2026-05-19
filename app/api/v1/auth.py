#app/api/v1/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserLogin, UserRead
from app.exceptions import BusinessRuleViolation

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserRead)
async def register(
    user_in: UserCreate, 
    db: AsyncSession = Depends(get_db)
):
    service = UserService()
    try:
        user = await service.register(db, user_in)
        return user
    except BusinessRuleViolation as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login")
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    service = UserService()
    try:
        result = await service.login(db, user_data)
        return result
    except BusinessRuleViolation as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )