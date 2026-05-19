from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, contains_eager
from app.models.library import Library
from app.models.book import Book

class LibraryService:
    async def get_user_library(self, db: AsyncSession, user_id: int) -> list[dict]:
        """Возвращает список книг пользователя из библиотеки в виде словарей."""
        result = await db.execute(
            select(Library)
            .where(Library.user_id == user_id)
            .options(selectinload(Library.book).selectinload(Book.author))
        )
        library_entries = result.scalars().all()
        books = [entry.book for entry in library_entries]
        return [
            {
                "id": book.id,
                "title": book.title,
                "author_name": book.author.name if book.author else "Неизвестный автор",
                "year": book.year,
                "pages": book.pages,
                "isbn": book.isbn,
                "description": book.description,
                "price_amount": float(book.price_amount),
                "stock": book.stock,
                "is_electronic": book.is_electronic,
            }
            for book in books
        ]