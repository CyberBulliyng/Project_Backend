import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserLogin
from app.models.user import User
from app.exceptions import BusinessRuleViolation

@pytest.fixture
def user_service():
    return UserService()

class TestRegister:
    @pytest.mark.asyncio
    async def test_register_success(self, user_service, mock_db):
        user_in = UserCreate(email="test@example.com", full_name="Test User", password="strong123")
        with patch.object(user_service.repo, 'get_by_email', return_value=None):
            with patch.object(user_service.repo, 'create', new_callable=AsyncMock) as mock_create:
                # Возвращаем реальный объект User
                created_user = User(
                    id=1,
                    email="test@example.com",
                    full_name="Test User",
                    role="customer",
                    hashed_password="hashed"
                )
                mock_create.return_value = created_user

                user = await user_service.register(mock_db, user_in)
                assert user == created_user
                mock_create.assert_called_once()
                # Проверяем, что в переданном словаре нет пароля в открытом виде
                args = mock_create.call_args[0][1]
                assert 'hashed_password' in args
                assert 'password' not in args
                mock_db.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_register_duplicate(self, user_service, mock_db):
        user_in = UserCreate(email="a@b.com", full_name="A", password="p")
        with patch.object(user_service.repo, 'get_by_email', return_value=User(id=1)):
            with pytest.raises(BusinessRuleViolation) as exc:
                await user_service.register(mock_db, user_in)
            assert "уже существует" in str(exc.value.detail)

class TestLogin:
    @pytest.mark.asyncio
    async def test_login_success(self, user_service, mock_db):
        user_in = UserLogin(email="test@test.com", password="secure")
        fake_user = User(id=2, email="test@test.com", hashed_password="hashed", full_name="Test")
        with patch.object(user_service.repo, 'get_by_email', return_value=fake_user):
            with patch('app.services.user_service.verify_password', return_value=True):
                result = await user_service.login(mock_db, user_in)
                assert 'access_token' in result
                assert result['token_type'] == 'bearer'

    @pytest.mark.asyncio
    async def test_login_bad_password(self, user_service, mock_db):
        user_in = UserLogin(email="x@y.com", password="wrong")
        fake_user = User(id=3, email="x@y.com", hashed_password="hashed", full_name="Test")
        with patch.object(user_service.repo, 'get_by_email', return_value=fake_user):
            with patch('app.services.user_service.verify_password', return_value=False):
                with pytest.raises(BusinessRuleViolation):
                    await user_service.login(mock_db, user_in)