import pytest
from tests.helpers import create_org, create_user_direct, bearer_token_for


@pytest.mark.asyncio
async def test_user_me_read_update_delete(client, db_session):
    u = await create_user_direct(db_session, email="u1@example.com", username="u1", role="USER", is_verified=True)
    token = await bearer_token_for(client, u.email)

    # GET /me
    r = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "u1@example.com"

    # PUT /me
    r2 = await client.put(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"first_name": "New", "last_name": "Name"},
    )
    assert r2.status_code == 200
    assert r2.json()["first_name"] == "New"

    # DELETE /me
    r3 = await client.delete("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r3.status_code == 204


@pytest.mark.asyncio
async def test_user_cannot_list_users(client, db_session):
    u = await create_user_direct(db_session, email="u2@example.com", username="u2", role="USER", is_verified=True)
    token = await bearer_token_for(client, u.email)

    r = await client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_manager_can_list_org_users_only(client, db_session):
    org1 = await create_org(db_session, name="Org1", slug="org1")
    org2 = await create_org(db_session, name="Org2", slug="org2")

    mgr = await create_user_direct(db_session, email="mgr@example.com", username="mgr", role="MANAGER", organization_id=org1.id)
    u1 = await create_user_direct(db_session, email="a@org1.com", username="a1", role="USER", organization_id=org1.id)
    u2 = await create_user_direct(db_session, email="b@org2.com", username="b2", role="USER", organization_id=org2.id)

    token = await bearer_token_for(client, mgr.email)

    r = await client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    emails = {x["email"] for x in r.json()}
    assert "mgr@example.com" in emails
    assert "a@org1.com" in emails
    assert "b@org2.com" not in emails

    # manager cannot view user in another org
    r2 = await client.get(f"/api/v1/users/{u2.id}", headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 403
    