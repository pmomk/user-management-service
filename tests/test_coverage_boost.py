import pytest
from tests.helpers import create_org, create_user_direct, bearer_token_for


@pytest.mark.asyncio
async def test_user_me_read_update_delete(client, db_session):
    u = await create_user_direct(db_session, email="u1@example.com", username="u1", role="USER", is_verified=True)
    token = await bearer_token_for(client, u.email)

    r = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200

    r2 = await client.put(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"first_name": "New", "last_name": "Name"},
    )
    assert r2.status_code == 200
    assert r2.json()["first_name"] == "New"

    r3 = await client.delete("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r3.status_code == 204


@pytest.mark.asyncio
async def test_manager_scope_and_forbidden(client, db_session):
    org1 = await create_org(db_session, name="Org1", slug="org1")
    org2 = await create_org(db_session, name="Org2", slug="org2")

    mgr = await create_user_direct(
        db_session,
        email="mgr@example.com",
        username="mgr",
        role="MANAGER",
        is_verified=True,
        organization_id=org1.id,
    )
    await create_user_direct(db_session, email="a@org1.com", username="a1", role="USER", is_verified=True, organization_id=org1.id)
    u2 = await create_user_direct(db_session, email="b@org2.com", username="b2", role="USER", is_verified=True, organization_id=org2.id)

    token = await bearer_token_for(client, mgr.email)

    r = await client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    emails = {x["email"] for x in r.json()}
    assert "a@org1.com" in emails
    assert "b@org2.com" not in emails

    r2 = await client.get(f"/api/v1/users/{u2.id}", headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 403


@pytest.mark.asyncio
async def test_admin_org_crud_and_invite_remove(client, db_session):
    admin = await create_user_direct(db_session, email="admin@example.com", username="admin", role="ADMIN", is_verified=True)
    token = await bearer_token_for(client, admin.email)

    # create org
    r = await client.post(
        "/api/v1/organizations",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Small Org", "slug": "small-org", "max_users": 2},
    )
    assert r.status_code == 201, r.text
    org_id = r.json()["id"]

    # get org
    r2 = await client.get(f"/api/v1/organizations/{org_id}", headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 200

    # update org
    r3 = await client.put(
        f"/api/v1/organizations/{org_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"max_users": 2},
    )
    assert r3.status_code == 200

    u1 = await create_user_direct(db_session, email="u1@x.com", username="u1x", is_verified=True)
    u2 = await create_user_direct(db_session, email="u2@x.com", username="u2x", is_verified=True)

    # invite users
    r4 = await client.post(
        f"/api/v1/organizations/{org_id}/users",
        params={"user_id": str(u1.id)},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r4.status_code == 200

    r5 = await client.post(
        f"/api/v1/organizations/{org_id}/users",
        params={"user_id": str(u2.id)},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r5.status_code == 200

    # list org users
    r6 = await client.get(f"/api/v1/organizations/{org_id}/users", headers={"Authorization": f"Bearer {token}"})
    assert r6.status_code == 200
    assert len(r6.json()) == 2

    # remove one user from org
    r7 = await client.delete(f"/api/v1/organizations/{org_id}/users/{u1.id}", headers={"Authorization": f"Bearer {token}"})
    assert r7.status_code == 204

    # delete org
    r8 = await client.delete(f"/api/v1/organizations/{org_id}", headers={"Authorization": f"Bearer {token}"})
    assert r8.status_code == 204


@pytest.mark.asyncio
async def test_admin_endpoints_access_and_non_admin_forbidden(client, db_session):
    admin = await create_user_direct(db_session, email="admin2@example.com", username="admin2", role="ADMIN", is_verified=True)
    token = await bearer_token_for(client, admin.email)

    r1 = await client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {token}"})
    assert r1.status_code == 200

    r2 = await client.get("/api/v1/admin/organizations", headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 200

    r3 = await client.get("/api/v1/admin/stats", headers={"Authorization": f"Bearer {token}"})
    assert r3.status_code == 200

    # non-admin forbidden
    user = await create_user_direct(db_session, email="plain@example.com", username="plain", role="USER", is_verified=True)
    user_token = await bearer_token_for(client, user.email)
    r4 = await client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {user_token}"})
    assert r4.status_code == 403