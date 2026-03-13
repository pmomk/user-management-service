import pytest
from tests.helpers import register_and_verify

@pytest.mark.asyncio
async def test_api_key_delete_invalidates(client, db_session):
    await register_and_verify(db_session, email="kdel@example.com", username="kdel")

    login = await client.post("/api/v1/auth/login", json={"email":"kdel@example.com","password":"SecurePass123!"})
    access = login.json()["access_token"]

    r = await client.post(
        "/api/v1/api-keys",
        headers={"Authorization": f"Bearer {access}"},
        json={"name":"to-delete","scopes":[]},
    )
    assert r.status_code == 201
    raw_key = r.json()["api_key"]
    key_id = r.json()["id"]

    # works
    ok = await client.get("/api/v1/service/ping", headers={"X-API-Key": raw_key})
    assert ok.status_code == 200

    # delete
    d = await client.delete(f"/api/v1/api-keys/{key_id}", headers={"Authorization": f"Bearer {access}"})
    assert d.status_code == 204

    # now should fail
    bad = await client.get("/api/v1/service/ping", headers={"X-API-Key": raw_key})
    assert bad.status_code in (401, 403)