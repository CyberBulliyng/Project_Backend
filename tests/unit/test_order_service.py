import pytest
from unittest.mock import AsyncMock, MagicMock ,patch
from decimal import Decimal
from app.services.order_service import OrderService
from app.models.order import Order
from app.models.user import User
from app.models.book import Book, Price
from app.models.author import Author
from app.exceptions import BusinessRuleViolation

@pytest.fixture
def order_service():
    return OrderService()

class TestCreateFromCart:
    @pytest.mark.asyncio
    async def test_empty_cart(self, order_service, mock_db):
        order_service.cart_repo.get_by_user = AsyncMock(return_value=[])
        with pytest.raises(BusinessRuleViolation) as exc:
            await order_service.create_from_cart(mock_db, user_id=1)
        assert "Корзина пуста" in str(exc.value.detail)

    @pytest.mark.asyncio
    async def test_successful_order(self, order_service, mock_db):
        # Реальный объект User
        user = User(
            id=1,
            email="user@test.com",
            full_name="Test",
            balance_kopecks=10000,
            role="customer",
            hashed_password="x"
        )

        # Настройка мока сессии
        mock_result = MagicMock()
        mock_result.scalar_one.return_value = user
        mock_db.execute.return_value = mock_result

        # Мок add для присвоения order.id
        def add_side_effect(obj):
            if isinstance(obj, Order):
                obj.id = 123
        mock_db.add.side_effect = add_side_effect
        mock_db.flush = AsyncMock()

        # Реальный объект Author
        author = Author(id=1, name="Test Author")
        # Реальный объект Book
        book = Book(
            id=100,
            title="Test Book",
            price=Price(kopecks=500, currency="RUB"),
            is_electronic=True,
            stock=0,
            author=author,
            author_id=1,
            year=2023,
            pages=100,
            isbn="111"
        )
        # Корзина
        from app.models.cart import CartItem
        cart_item = CartItem(id=1, user_id=1, book_id=100, quantity=2)
        cart_item.book = book
        order_service.cart_repo.get_by_user = AsyncMock(return_value=[cart_item])
        order_service.cart_repo.clear = AsyncMock()

        with patch('app.services.order_service.send_order_confirmation', new_callable=AsyncMock) as mock_email:
            result = await order_service.create_from_cart(mock_db, user_id=1)
            assert result is not None
            assert result['order_id'] == 123
            assert result['status'] == 'created'
            assert user.balance_kopecks == 10000 - 1000  # 2 * 500
            mock_email.assert_called_once_with("user@test.com", 123, "created")

    @pytest.mark.asyncio
    async def test_insufficient_balance(self, order_service, mock_db):
        user = User(
            id=1,
            email="user@test.com",
            full_name="Test",
            balance_kopecks=100,
            role="customer",
            hashed_password="x"
        )
        mock_result = MagicMock()
        mock_result.scalar_one.return_value = user
        mock_db.execute.return_value = mock_result

        book = Book(
            id=100,
            title="Test Book",
            price=Price(kopecks=200, currency="RUB"),
            is_electronic=True,
            stock=0
        )
        from app.models.cart import CartItem
        cart_item = CartItem(id=1, user_id=1, book_id=100, quantity=1)
        cart_item.book = book
        order_service.cart_repo.get_by_user = AsyncMock(return_value=[cart_item])

        with pytest.raises(BusinessRuleViolation) as exc:
            await order_service.create_from_cart(mock_db, user_id=1)
        assert "Недостаточно средств" in str(exc.value.detail)