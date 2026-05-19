import pytest
from app.services.favorite_service import FavoriteService
from app.models.favorite import Favorite
from app.models.book import Book, Price

class FakeFavoriteRepo:
    def __init__(self):
        self._favorites = []   # список Favorite
        self._books = {}       # book_id -> Book

    def add_book(self, book: Book):
        """Добавить книгу в «базу» репозитория."""
        self._books[book.id] = book

    async def get_by_user(self, db, user_id: int):
        return [f for f in self._favorites if f.user_id == user_id]

    async def toggle(self, db, user_id: int, book_id: int):
        # удаление, если уже существует
        for f in self._favorites:
            if f.user_id == user_id and f.book_id == book_id:
                self._favorites.remove(f)
                return
        # добавление
        fav = Favorite(user_id=user_id, book_id=book_id)
        book = self._books.get(book_id)
        if book:
            fav.book = book          # имитируем подгрузку связи
        self._favorites.append(fav)

    async def remove(self, db, user_id: int, book_id: int):
        self._favorites = [f for f in self._favorites
                           if not (f.user_id == user_id and f.book_id == book_id)]

@pytest.fixture
def fav_service():
    service = FavoriteService()
    service.repo = FakeFavoriteRepo()
    return service

class TestToggle:
    @pytest.mark.asyncio
    async def test_toggle_add_and_remove(self, fav_service, mock_db):
        # Arrange – создаём книгу и добавляем в репозиторий
        book = Book(id=100, title="Test Book", price=Price(kopecks=500),
                    is_electronic=True, stock=0)
        fav_service.repo.add_book(book)

        # Act – добавляем в избранное
        await fav_service.toggle(mock_db, user_id=1, book_id=100)
        # Assert – книга появилась в списке
        favorites = await fav_service.get_favorites(mock_db, user_id=1)
        assert len(favorites) == 1
        assert favorites[0]['book_id'] == 100
        assert favorites[0]['title'] == "Test Book"

        # Act – удаляем ту же книгу
        await fav_service.toggle(mock_db, user_id=1, book_id=100)
        # Assert – список пуст
        favorites = await fav_service.get_favorites(mock_db, user_id=1)
        assert len(favorites) == 0