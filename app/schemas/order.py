from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from app.models.order import OrderStatus

class OrderItemRead(BaseModel):
    book_id: int
    title: str
    quantity: int
    price_at_purchase: Decimal

class OrderRead(BaseModel):
    id: int
    user_id: int
    status: OrderStatus
    total_amount: Decimal
    items: List[OrderItemRead]
    created_at: str

    class Config:
        from_attributes = True

class OrderStatusUpdate(BaseModel):
    status: OrderStatus