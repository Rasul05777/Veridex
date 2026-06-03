import pytest
import time
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from src.infrastructure.persistence.db.models.base import Base
from src.infrastructure.persistence.db.repositories.task_repo import SqlAlchemyTaskRepo
from src.infrastructure.persistence.db.repositories.context_repo import SqlAlchemyContextRepo
from src.domain.task.value_objects.task_status import TaskStatus


@pytest.fixture
async def session_factory():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_and_get_task(session_factory):
    async with session_factory() as session:
        repo = SqlAlchemyTaskRepo(session)
        task = await repo.create("find vulns", "https://example.com")
        assert task.id is not None
        assert task.goal == "find vulns"
        assert task.status.value == "queued"

        fetched = await repo.get_by_id(task.id)
        assert fetched is not None
        assert fetched.goal == "find vulns"


@pytest.mark.asyncio
async def test_get_task_returns_none_for_missing(session_factory):
    async with session_factory() as session:
        repo = SqlAlchemyTaskRepo(session)
        result = await repo.get_by_id(9999)
        assert result is None


@pytest.mark.asyncio
async def test_update_task_status(session_factory):
    task_id = None
    async with session_factory() as session:
        repo = SqlAlchemyTaskRepo(session)
        task = await repo.create("x", "https://example.com")
        task_id = task.id
        await repo.update_status(task_id, TaskStatus("running"))

    async with session_factory() as session:
        repo = SqlAlchemyTaskRepo(session)
        task = await repo.get_by_id(task_id)
        assert task.status.value == "running"


@pytest.mark.asyncio
async def test_save_and_get_context(session_factory):
    task_id = None
    async with session_factory() as session:
        task_repo = SqlAlchemyTaskRepo(session)
        task = await task_repo.create("x", "https://example.com")
        task_id = task.id

    async with session_factory() as session:
        ctx_repo = SqlAlchemyContextRepo(session)
        await ctx_repo.save(task_id, "thought", "I will scan.", "reason")
        entries = await ctx_repo.get_by_task(task_id)
        assert len(entries) == 1
        assert entries[0].type == "thought"
        assert entries[0].message == "I will scan."
