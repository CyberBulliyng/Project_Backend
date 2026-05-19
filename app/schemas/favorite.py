from pydantic import BaseModel

class FavoriteRead(BaseModel):
    id: int
    book_id: int
    title: str
    author_name: str
    price_amount: float

    class Config:
        from_attributes = True