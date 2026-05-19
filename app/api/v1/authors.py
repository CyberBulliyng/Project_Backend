from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.author import Author
from app.services.author_service import AuthorService
from app.schemas.author import AuthorRead

router = APIRouter(prefix="/authors", tags=["authors"])

@router.get("/", response_model=list[AuthorRead])
async def get_authors(db: AsyncSession = Depends(get_db)):
    service = AuthorService()
    authors = await service.get_all_authors(db)
    return authors
