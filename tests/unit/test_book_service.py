import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.book_service import BookService
from app.models.book import Book, Price
from app.models.author import Author
from app.utils.pagination import PaginatedResponse

@pytest.fixture
def book_service():
    return BookService()

class TestGetBooks:
    @pytest.mark.asyncio
    async def test_get_books_returns_cached(self, book_service, mock_db, mock_redis):
        cached_data = {"items": [], "total": 0, "page": 1, "size": 20}
        with patch('app.services.book_service.cache_get', return_value=cached_data):
            result = await book_service.get_books(mock_db, page=1, size=20)
            assert result == cached_data
            book_service.repo.list_with_filters = AsyncMock()
            book_service.repo.list_with_filters.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_books_no_cache(self, book_service, mock_db, mock_redis):
        with patch('app.services.book_service.cache_get', return_value=None):
            author = Author(id=1, name="Author")
            book = Book(
                id=1,
                title="Test",
                price=Price(kopecks=1000),
                author=author,
                year=2023,
                pages=100,
                is_electronic=False,
                stock=5,
                description="desc"
            )
            paginated = PaginatedResponse(items=[book], total=1, page=1, size=20, pages=1)
            book_service.repo.list_with_filters = AsyncMock(return_value=paginated)
            with patch('app.services.book_service.cache_set', new_callable=AsyncMock) as mock_cache_set:
                result = await book_service.get_books(mock_db, page=1, size=20)
                assert len(result['items']) == 1
                assert result['items'][0]['title'] == "Test"
                mock_cache_set.assert_called_once()