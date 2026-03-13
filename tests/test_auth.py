import pytest

from tests.helpers import register_and_verify


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_register_then_login_requires_verification(client):
    # register
    r = await client.post("/api/v1/auth/register", json={
        "email": "bob@example.com",
        "username": "bob",
        "password": "SecurePass123!",
        "first_name": "Bob",
        "last_name": "B",
    })
    assert r.status_code == 201

    # login should fail because not verified
    r2 = await client.post("/api/v1/auth/login", json={
        "email": "bob@example.com",
        "password": "SecurePass123!",
    })
    assert r2.status_code in (403, 401)


@pytest.mark.asyncio
async def test_register_verify_login_refresh_rotation(client, db_session):
    user = await register_and_verify(db_session, email="alice@example.com", username="alice")

    # login
    r = await client.post("/api/v1/auth/login", json={"email": "alice@example.com", "password": "SecurePass123!"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert "refresh_token" in data
    old_refresh = data["refresh_token"]

    # refresh -> new refresh token
    rr = await client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert rr.status_code == 200
    new_data = rr.json()
    assert new_data["refresh_token"] != old_refresh

    # old refresh should now be invalid (rotated)
    rr2 = await client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert rr2.status_code in (401, 403)