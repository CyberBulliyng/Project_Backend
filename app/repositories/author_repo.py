from app.models.author import Author
from .base import BaseRepository

class AuthorRepository(BaseRepository[Author]):
    def __init__(self):
        super().__init__(Author)