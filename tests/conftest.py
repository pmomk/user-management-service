import os
import asyncio
import pathlib
import pytest
import uuid

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import text

from alembic import command
from alembic.config import Config as AlembicConfig

# IMPORTANT: Ensure tests use .env.test
os.environ.setdefault("ENVIRONMENT", "test")

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
ENV_TEST_PATH = PROJECT_ROOT / ".env.test"


def _load_env_file(path: pathlib.Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


_load_env_file(ENV_TEST_PATH)

TEST_DATABASE_URL = os.environ.get("DATABASE_URL")
if not TEST_DATABASE_URL:
    raise RuntimeError("DATABASE_URL missing. Create .env.test with DATABASE_URL for test_db")


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def db_engine():
    engine = create_async_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    yield engine
    await engine.dispose()


def _alembic_cfg() -> AlembicConfig:
    cfg = AlembicConfig(str(PROJECT_ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(PROJECT_ROOT / "alembic"))
    return cfg


@pytest.fixture(scope="session", autouse=True)
async def apply_migrations(db_engine):
    """
    Apply Alembic migrations to the test database once per test session.
    Alembic uses a sync engine, so we pass a sync URL (without +asyncpg).
    """
    cfg = _alembic_cfg()

    sync_url = TEST_DATABASE_URL.replace("+asyncpg", "")
    cfg.set_main_option("sqlalchemy.url", sync_url)

    # Upgrade to latest
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
async def clean_db(db_engine):
    """
    Clean all app tables before each test.
    TRUNCATE ... CASCADE keeps schema but wipes rows.
    """
    tables = [
        "refresh_tokens",
        "api_keys",
        "audit_logs",
        "users",
        "organizations",
    ]

    async with db_engine.begin() as conn:
        # Ensure consistent cleanup even if some tables are empty
        for t in tables:
            await conn.execute(text(f"TRUNCATE TABLE {t} CASCADE;"))

    yield


@pytest.fixture
async def db_session(db_engine) -> AsyncSession:
    SessionLocal = async_sessionmaker(bind=db_engine, expire_on_commit=False, class_=AsyncSession)
    async with SessionLocal() as session:
        yield session


@pytest.fixture
async def client(db_session):
    from app.main import create_app
    from app.database import get_db

    app = create_app()

    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    test_client_id = str(uuid.uuid4())

    async with AsyncClient(
        app=app,
        base_url="http://test",
        headers={"X-Test-Client": test_client_id},
    ) as ac:
        yield ac