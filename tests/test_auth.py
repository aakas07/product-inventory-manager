import pytest

pytestmark = pytest.mark.asyncio


async def test_register_and_login(client):
    resp = await client.post(
        "/auth/register", json={"email": "user@example.com", "password": "secret123"}
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "user@example.com"

    resp = await client.post(
        "/auth/login",
        data={"username": "user@example.com", "password": "secret123"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


async def test_register_duplicate_email(client):
    payload = {"email": "dup@example.com", "password": "secret123"}
    await client.post("/auth/register", json=payload)
    resp = await client.post("/auth/register", json=payload)
    assert resp.status_code == 400


async def test_login_wrong_password(client):
    await client.post(
        "/auth/register", json={"email": "user2@example.com", "password": "secret123"}
    )
    resp = await client.post(
        "/auth/login",
        data={"username": "user2@example.com", "password": "wrongpass"},
    )
    assert resp.status_code == 401
