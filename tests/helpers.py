from app.schemas.auth import RegisterRequest
from app.services.auth_service import register_user, verify_email_token
from app.models import User, Organization
from app.utils.security import hash_password


async def register_and_verify(db, email="alice@example.com", username="alice", password="SecurePass123!"):
    user, token = await register_user(
        db,
        RegisterRequest(
            email=email,
            username=username,
            password=password,
            first_name="Alice",
            last_name="Smith",
        ),
    )
    await verify_email_token(db, token)
    await db.refresh(user)
    return user


async def create_org(db, name="Org A", slug="org-a", max_users=100, is_active=True) -> Organization:
    org = Organization(name=name, slug=slug, max_users=max_users, is_active=is_active)
    db.add(org)
    await db.commit()
    await db.refresh(org)
    return org


async def create_user_direct(
    db,
    *,
    email: str,
    username: str,
    password: str = "SecurePass123!",
    role: str = "USER",
    is_verified: bool = True,
    is_active: bool = True,
    organization_id=None,
    first_name="Test",
    last_name="User",
) -> User:
    user = User(
        email=email,
        username=username,
        password_hash=hash_password(password),
        first_name=first_name,
        last_name=last_name,
        role=role,
        is_verified=is_verified,
        is_active=is_active,
        organization_id=organization_id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def bearer_token_for(client, email: str, password: str = "SecurePass123!"):
    r = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]