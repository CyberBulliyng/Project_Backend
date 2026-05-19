import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.cart_service import CartService
from app.models.book import Book, Price
from app.models.author import Author
from app.exceptions import BusinessRuleViolation

@pytest.fixture
def cart_service():
    return CartService()

class TestAddItem:
    @pytest.mark.asyncio
    async def test_add_electronic_always_ok(self, cart_service, mock_db):
        book = Book(
            id=10,
            title="Electronic",
            price=Price(kopecks=500),
            is_electronic=True,
            stock=0
        )
        cart_service.book_repo.get = AsyncMock(return_value=book)

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db.execute.return_value = mock_result

        cart_service.cart_repo.create = AsyncMock()
        await cart_service.add_item(mock_db, user_id=1, book_id=10, quantity=1)
        cart_service.cart_repo.create.assert_called_once()
        mock_db.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_add_physical_out_of_stock(self, cart_service, mock_db):
        book = Book(
            id=10,
            title="Physical",
            price=Price(kopecks=500),
            is_electronic=False,
            stock=0
        )
        cart_service.book_repo.get = AsyncMock(return_value=book)
        with pytest.raises(BusinessRuleViolation) as exc:
            await cart_service.add_item(mock_db, user_id=1, book_id=10)
        assert "Недостаточно книг" in str(exc.value.detail)

    @pytest.mark.asyncio
    async def test_add_duplicate(self, cart_service, mock_db):
        book = Book(
            id=10,
            title="Dup",
            price=Price(kopecks=100),
            is_electronic=False,
            stock=5
        )
        cart_service.book_repo.get = AsyncMock(return_value=book)

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = MagicMock()  # здесь можно MagicMock, потому что это результат запроса
        mock_db.execute.return_value = mock_result

        with pytest.raises(BusinessRuleViolation) as exc:
            await cart_service.add_item(mock_db, user_id=1, book_id=10)
        assert "уже в корзине" in str(exc.value.detail)