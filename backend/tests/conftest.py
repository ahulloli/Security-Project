import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from unittest.mock import AsyncMock, MagicMock

from app.main import app
from app.core.database import get_db, Base
from app.core.elasticsearch import get_es

TEST_DB_URL = "sqlite+aiosqlite:///./test.db"


@pytest_asyncio.fixture(scope="function")
async def db_session():
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def mock_es():
    es = AsyncMock()
    es.index = AsyncMock(return_value={"result": "created"})
    es.search = AsyncMock(return_value={"hits": {"hits": []}})
    es.update = AsyncMock(return_value={"result": "updated"})
    es.indices = AsyncMock()
    es.indices.exists = AsyncMock(return_value=False)
    es.indices.create = AsyncMock(return_value={})
    return es


@pytest_asyncio.fixture(scope="function")
async def client(db_session, mock_es):
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_es] = lambda: mock_es
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
