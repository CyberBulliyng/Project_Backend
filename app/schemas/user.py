from pydantic import BaseModel, EmailStr, computed_field
from decimal import Decimal
from app.models.user import UserRole

class RoleUpdate(BaseModel):
    role: UserRole

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    balance_kopecks: int

    @computed_field
    @property
    def balance_rub(self) -> Decimal:
        """Конвертация копеек в рубли для фронтенда"""
        return Decimal(self.balance_kopecks) / 100

    class Config:
        from_attributes = True