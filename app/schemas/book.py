from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


class BookCreate(BaseModel):
    title: str
    author_id: int = Field(..., gt=0)
    year: Optional[int] = None
    pages: Optional[int] = None
    isbn: Optional[str] = None
    description: Optional[str] = None
    price_rub: Decimal = Field(..., alias="price_amount")
    is_electronic: bool = False
    stock: int = 0

    class Config:
        allow_population_by_field_name = True

    def to_kopecks(self) -> int:
        return int(self.price_rub * 100)


class BookRead(BaseModel):
    id: int
    title: str
    author_name: str
    year: int
    pages: int
    isbn: Optional[str] = None
    description: Optional[str] = None
    price_rub: Decimal = Field(..., alias="price_amount")
    is_electronic: bool
    stock: int

    class Config:
        from_attributes = True
        populate_by_name = True