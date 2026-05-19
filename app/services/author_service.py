from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.author_repo import AuthorRepository

class AuthorService:
    def __init__(self):
        self.repo = AuthorRepository()

    async def get_all_authors(self, db: AsyncSession):
        return await self.repo.get_all(db)