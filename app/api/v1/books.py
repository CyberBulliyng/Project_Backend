# app/api/v1/books.py
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.book_service import BookService
from app.schemas.book import BookCreate, BookRead
from typing import Optional

router = APIRouter(prefix="/books", tags=["books"])


@router.get("/", response_model=dict)
async def list_books(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort: str = Query("title"),
    author: Optional[str] = None,
    search: Optional[str] = Query(None, description="Поиск по названию и описанию"),
    is_electronic: bool | None = None,
    hide_out_of_stock: bool = False,
    db: AsyncSession = Depends(get_db)
):
    service = BookService()
    return await service.get_books(db, page=page, size=size, sort_by=sort, author_name=author, search=search, is_electronic=is_electronic, hide_out_of_stock=hide_out_of_stock)


@router.get("/{book_id}")
async def get_book(book_id: int, db: AsyncSession = Depends(get_db)):
    service = BookService()
    book = await service.get_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return book
