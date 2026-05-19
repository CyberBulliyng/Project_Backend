from pydantic import BaseModel
from typing import List, Optional

class CartItemAdd(BaseModel):
    book_id: int
    quantity: int = 1

class CartItemUpdate(BaseModel):
    quantity: int

class CartItemRead(BaseModel):
    id: int
    book_id: int
    title: str
    author_name: Optional[str] = None
    price_amount: float
    quantity: int
    stock: int | None = None
    is_electronic: bool = False

class CartRead(BaseModel):
    items: List[CartItemRead]
    total: float