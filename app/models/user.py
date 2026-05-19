from enum import Enum
from datetime import datetime
from sqlalchemy import String, Enum as SQLEnum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base


class UserRole(str, Enum):
    ADMIN = "admin"
    EMPLOYEE = "employee"
    CUSTOMER = "customer"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(SQLEnum(UserRole), default=UserRole.CUSTOMER)

    balance_kopecks: Mapped[int] = mapped_column(Integer, default=0)

    orders: Mapped[list["Order"]] = relationship("Order", back_populates="user", lazy="selectin")
    cart_items: Mapped[list["CartItem"]] = relationship("CartItem", back_populates="user")
    favorites: Mapped[list["Favorite"]] = relationship("Favorite", back_populates="user")
    balance_transactions: Mapped[list["BalanceTransaction"]] = relationship(
        "BalanceTransaction", 
        back_populates="user", 
        lazy="selectin",
        cascade="all, delete-orphan"
    )
    
    library: Mapped[list["Library"]] = relationship(
        "Library", back_populates="user", lazy="selectin"
    )