import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from mongomock_motor import AsyncMongoMockClient

from app import database, main


@pytest_asyncio.fixture(autouse=True)
async def mock_db(monkeypatch):
    """Replace the real MongoDB collections with an in-memory mongomock client for every test."""
    mock_client = AsyncMongoMockClient()
    mock_db = mock_client["test_inventory_db"]

    monkeypatch.setattr(database, "products_collection", mock_db["products"])
    monkeypatch.setattr(database, "users_collection", mock_db["users"])

    # Routers imported the collection objects directly, so patch those references too
    from app.routers import auth as auth_router
    from app.routers import products as products_router

    monkeypatch.setattr(auth_router, "users_collection", mock_db["users"])
    monkeypatch.setattr(products_router, "products_collection", mock_db["products"])

    import app.auth as auth_module
    monkeypatch.setattr(auth_module, "users_collection", mock_db["users"])

    yield mock_db


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=main.app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
