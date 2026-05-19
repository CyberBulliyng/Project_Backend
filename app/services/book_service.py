# services/book_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.repositories.book_repo import BookRepository
from app.schemas.book import BookCreate
from app.models.book import Book
from app.models.author import Author
from app.core.cache import cache_get, cache_set, cache_delete_pattern
from sqlalchemy.exc import IntegrityError
from app.exceptions import BusinessRuleViolation
from sqlalchemy import update, delete


class BookService:
    def __init__(self):
        self.repo = BookRepository()

    async def get_books(
        self,
        db: AsyncSession,
        page: int = 1,
        size: int = 20,
        sort_by: str = "title",
        author_name: str | None = None,
        search: str | None = None,
        is_electronic: bool | None = None,
        hide_out_of_stock: bool = False,
    ):

        cache_key = f"books:{page}:{size}:{sort_by}:{author_name}:{search}:{is_electronic}:{hide_out_of_stock}"

        # Кэшируем только если нет поискового запроса
        if not search and not author_name:
            cached = await cache_get(cache_key)
            if cached:
                return cached

        result = await self.repo.list_with_filters(
            db, page, size, sort_by, author_name, search,
            is_electronic=is_electronic,
            hide_out_of_stock=hide_out_of_stock,
        )
        items = [
            {
                "id": book.id,
                "title": book.title,
                "author_name": book.author.name if book.author else "Неизвестный автор",
                "year": book.year,
                "pages": book.pages,
                "price_amount": float(book.price_amount),
                "stock": book.stock,
                "description": book.description,
                "is_electronic": book.is_electronic,
            }
            for book in result.items
        ]
        response = {
            "items": items,
            "total": result.total,
            "page": result.page,
            "size": result.size,
        }

        if not search and not author_name:
            await cache_set(cache_key, response, ttl=60)

        return response

    async def get_by_id(self, db: AsyncSession, book_id: int):
        stmt = select(Book).options(selectinload(Book.author)).where(Book.id == book_id)
        result = await db.execute(stmt)
        book = result.scalar_one_or_none()
        if not book:
            return None
        return {
            "id": book.id,
            "title": book.title,
            "author_id": book.author_id,  
            "author_name": book.author.name if book.author else "Неизвестный автор",
            "year": book.year,
            "pages": book.pages,
            "isbn": book.isbn,
            "description": book.description,
            "price_amount": float(book.price_amount),
            "stock": book.stock,
            "is_electronic": book.is_electronic,
        }

    async def create(self, db: AsyncSession, book_in: BookCreate):
        # проверка автора
        author = await db.get(Author, book_in.author_id)
        if not author:
            raise BusinessRuleViolation("Автор с указанным ID не найден")

        data = book_in.model_dump(exclude={'price_rub'})
        data['price_kopecks'] = book_in.to_kopecks()
        try:
            book = await self.repo.create(db, data)   # только добавляет в сессию
            await db.flush()                          # получаем id, но не коммитим

            # загружаем полную книгу (внутри той же транзакции)
            stmt = select(Book).options(selectinload(Book.author)).where(Book.id == book.id)
            result = await db.execute(stmt)
            book_full = result.scalar_one()
            response = {
                "id": book_full.id,
                "title": book_full.title,
                "author_id": book_full.author_id,
                "author_name": book_full.author.name if book_full.author else "Неизвестный автор",
                "year": book_full.year,
                "pages": book_full.pages,
                "price_amount": float(book_full.price_amount),
                "stock": book_full.stock,
                "description": book_full.description,
                "is_electronic": book_full.is_electronic,
            }
            await db.commit()
            await cache_delete_pattern("books:*")
            return response
        except IntegrityError as e:
            await db.rollback()
            if 'books_isbn_key' in str(e.orig):
                raise BusinessRuleViolation("Книга с таким ISBN уже существует")
            raise

    async def update_book(self, db: AsyncSession, book_id: int, book_in: BookCreate):
        from app.models.book import Book
        data = book_in.model_dump(exclude={'price_rub'})
        data['price_kopecks'] = book_in.to_kopecks()
        stmt = update(Book).where(Book.id == book_id).values(**data)
        await db.execute(stmt)
        await db.commit()
        await cache_delete_pattern("books:*")

    async def delete_book(self, db: AsyncSession, book_id: int):
        from app.models.book import Book
        stmt = delete(Book).where(Book.id == book_id)
        await db.execute(stmt)
        await db.commit()
        await cache_delete_pattern("books:*")