import os

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# Use test database or same as main (for now)
TEST_DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+asyncpg://user:pass@localhost/spendly_test")


@pytest.fixture
async def db_session() -> AsyncSession:
    """Provide async database session for tests."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

    async with AsyncSessionLocal() as session:
        yield session

    await engine.dispose()
