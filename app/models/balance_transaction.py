from sqlalchemy import ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from .base import Base


class BalanceTransaction(Base):
    __tablename__ = "balance_transactions"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    amount_kopecks: Mapped[int] = mapped_column(Integer)
    type: Mapped[str] = mapped_column(String(50))
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(
        "User", 
        back_populates="balance_transactions",
        lazy="selectin"
    )
    
    order: Mapped["Order | None"] = relationship(
        "Order", 
        lazy="selectin"
    )