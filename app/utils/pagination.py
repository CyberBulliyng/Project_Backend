from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func
from dataclasses import dataclass
from typing import Any

@dataclass
class PaginatedResponse:
    items: list
    total: int
    page: int
    size: int
    pages: int

    @staticmethod
    async def from_query(db: AsyncSession, stmt: Any, page: int = 1, size: int = 20):
        # Подсчёт общего количества
        count_stmt = stmt.with_only_columns(func.count()).order_by(None)
        total = (await db.execute(count_stmt)).scalar() or 0

        # Основной запрос с пагинацией
        result = await db.execute(stmt.offset((page - 1) * size).limit(size))
        items = result.scalars().all()

        return PaginatedResponse(
            items=items,
            total=total,
            page=page,
            size=size,
            pages=(total + size - 1) // size if size > 0 else 0
        )