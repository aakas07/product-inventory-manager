import pytest

pytestmark = pytest.mark.asyncio


async def get_auth_headers(client, email="prod_user@example.com", password="secret123"):
    await client.post("/auth/register", json={"email": email, "password": password})
    resp = await client.post("/auth/login", data={"username": email, "password": password})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def test_create_and_get_product(client):
    headers = await get_auth_headers(client)
    payload = {
        "name": "Wireless Mouse",
        "description": "Ergonomic wireless mouse",
        "category": "Electronics",
        "price": 19.99,
        "quantity": 100,
        "sku": "WM-001",
    }
    resp = await client.post("/products/", json=payload, headers=headers)
    assert resp.status_code == 201
    product_id = resp.json()["_id"]

    resp = await client.get(f"/products/{product_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Wireless Mouse"


async def test_duplicate_sku_rejected(client):
    headers = await get_auth_headers(client, email="sku_user@example.com")
    payload = {
        "name": "Keyboard",
        "category": "Electronics",
        "price": 29.99,
        "quantity": 50,
        "sku": "KB-100",
    }
    resp1 = await client.post("/products/", json=payload, headers=headers)
    assert resp1.status_code == 201
    resp2 = await client.post("/products/", json=payload, headers=headers)
    assert resp2.status_code == 400


async def test_update_and_delete_product(client):
    headers = await get_auth_headers(client, email="update_user@example.com")
    payload = {
        "name": "Monitor",
        "category": "Electronics",
        "price": 149.99,
        "quantity": 10,
        "sku": "MON-500",
    }
    resp = await client.post("/products/", json=payload, headers=headers)
    product_id = resp.json()["_id"]

    resp = await client.put(
        f"/products/{product_id}", json={"quantity": 5}, headers=headers
    )
    assert resp.status_code == 200
    assert resp.json()["quantity"] == 5

    resp = await client.delete(f"/products/{product_id}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get(f"/products/{product_id}", headers=headers)
    assert resp.status_code == 404


async def test_requires_authentication(client):
    resp = await client.get("/products/")
    assert resp.status_code == 401
