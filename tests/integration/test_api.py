import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

class TestBooksEndpoint:
    @pytest.mark.asyncio
    async def test_list_books(self, client):
        response = await client.get("/api/v1/books/")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data