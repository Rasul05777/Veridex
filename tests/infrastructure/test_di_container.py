import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from src.infrastructure.persistence.db.models.base import Base
from src.infrastructure.init import init_container
from src.infrastructure.mediator.base import Mediator
from src.infrastructure.task_queue import AsyncTaskQueue


@pytest.fixture
async def container_with_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    container = init_container(session_factory=factory)
    yield container
    await engine.dispose()


@pytest.mark.asyncio
async def test_container_resolves_mediator(container_with_db):
    mediator = container_with_db.resolve(Mediator)
    assert isinstance(mediator, Mediator)


@pytest.mark.asyncio
async def test_container_resolves_queue(container_with_db):
    queue = container_with_db.resolve(AsyncTaskQueue)
    assert isinstance(queue, AsyncTaskQueue)
