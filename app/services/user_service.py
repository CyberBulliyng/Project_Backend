# app/services/user_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_repo import UserRepository
from app.core.security import get_password_hash, verify_password, create_access_token
from app.schemas.user import UserCreate, UserLogin
from app.exceptions import BusinessRuleViolation
from app.models.user import UserRole

class UserService:
    def __init__(self):
        self.repo = UserRepository()

    async def register(self, db: AsyncSession, user_in: UserCreate):
        existing = await self.repo.get_by_email(db, user_in.email)
        if existing:
            raise BusinessRuleViolation("Пользователь с таким email уже существует")

        hashed_password = get_password_hash(user_in.password)
        user_dict = user_in.dict(exclude={"password"})
        user_dict["hashed_password"] = hashed_password
        
        user = await self.repo.create(db, user_dict)
        await db.commit()
        await db.refresh(user)
        return user

    async def login(self, db: AsyncSession, user_in: UserLogin):
        user = await self.repo.get_by_email(db, user_in.email)
        if not user or not verify_password(user_in.password, user.hashed_password):
            raise BusinessRuleViolation("Неверный email или пароль")

        access_token = create_access_token(data={"sub": str(user.id)})
        return {"access_token": access_token, "token_type": "bearer"}
    
    async def get_by_email(self, db: AsyncSession, email: str):
        return await self.repo.get_by_email(db, email)

    async def get_by_id(self, db: AsyncSession, user_id: int):
        return await self.repo.get(db, user_id)

    async def get_all_users(self, db: AsyncSession):
        """Получить всех пользователей (для админа)"""
        return await self.repo.get_all(db)

    async def update_role(self, db: AsyncSession, user_id: int, new_role: str):
        user = await self.repo.get(db, user_id)
        if not user:
            raise BusinessRuleViolation("Пользователь не найден")
        if new_role not in [r.value for r in UserRole]:
            raise BusinessRuleViolation("Недопустимая роль")
        user.role = new_role
        await db.commit()

    async def delete_user(self, db: AsyncSession, user_id: int):
        user = await self.repo.get(db, user_id)
        if not user:
            raise BusinessRuleViolation("Пользователь не найден")
        await db.delete(user)
        await db.commit()