from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.book import Book
from app.models.author import Author
from .base import BaseRepository

class BookRepository(BaseRepository[Book]):
    def __init__(self):
        super().__init__(Book)

    async def list_with_filters(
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
        stmt = select(Book).options(selectinload(Book.author)).join(Author)

        if author_name:
            stmt = stmt.where(Author.name.ilike(f"%{author_name}%"))

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                Book.title.ilike(pattern) | Book.description.ilike(pattern)
            )

        # Фильтр по типу книги
        if is_electronic == True:
            stmt = stmt.where(Book.is_electronic == True)
        elif is_electronic == False:
            stmt = stmt.where(Book.is_electronic == False)

        # Скрываем отсутствующие физические книги
        if hide_out_of_stock:
            if is_electronic == False:
                stmt = stmt.where(Book.stock > 0)
            elif is_electronic is None:
                stmt = stmt.where(
                    (Book.is_electronic == True) | ((Book.is_electronic == False) & (Book.stock > 0))
                )


        if sort_by == "price":
            stmt = stmt.order_by(Book.price_kopecks.desc())
        else:
            stmt = stmt.order_by(Book.title)

        return await self.paginate(db, stmt, page, size)

    async def get_by_id(self, db: AsyncSession, book_id: int):
        stmt = select(Book).options(selectinload(Book.author)).where(Book.id == book_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()