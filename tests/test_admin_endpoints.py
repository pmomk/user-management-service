import pytest
from tests.helpers import create_user_direct, bearer_token_for, create_org


@pytest.mark.asyncio
async def test_admin_stats_and_lists(client, db_session):
    admin = await create_user_direct(db_session, email="admin3@example.com", username="admin3", role="ADMIN", is_verified=True)
    org = await create_org(db_session, name="OrgZ", slug="orgz")
    _ = await create_user_direct(db_session, email="u@orgz.com", username="uorgz", role="USER", is_verified=True, organization_id=org.id)

    token = await bearer_token_for(client, admin.email)

    r1 = await client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {token}"})
    assert r1.status_code == 200
    assert len(r1.json()) >= 2

    r2 = await client.get("/api/v1/admin/organizations", headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 200
    assert len(r2.json()) >= 1

    r3 = await client.get("/api/v1/admin/stats", headers={"Authorization": f"Bearer {token}"})
    assert r3.status_code == 200
    body = r3.json()
    assert body["users"] >= 2
    assert body["organizations"] >= 1


@pytest.mark.asyncio
async def test_non_admin_cannot_access_admin(client, db_session):
    user = await create_user_direct(db_session, email="plain@example.com", username="plain", role="USER", is_verified=True)
    token = await bearer_token_for(client, user.email)

    r = await client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403
    