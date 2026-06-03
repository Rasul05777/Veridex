import pytest
from unittest.mock import AsyncMock
from datetime import datetime
from src.application.task.queries.get_task import GetTaskQuery, GetTaskQueryHandler
from src.application.task.queries.get_task_context import GetTaskContextQuery, GetTaskContextQueryHandler
from src.application.task.dto.task_dto import ContextEntryDTO
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus
from src.domain.task.exceptions import TaskNotFound


def _make_task() -> Task:
    task = object.__new__(Task)
    task.id = 1
    task.goal = "find vulns"
    task.target = Target("https://example.com")
    task.status = TaskStatus("done")
    task.created_at = datetime(2026, 1, 1)
    task._events = []
    return task


@pytest.mark.asyncio
async def test_get_task_returns_dto():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=_make_task())
    handler = GetTaskQueryHandler(task_repo=repo)
    result = await handler.handle(GetTaskQuery(task_id=1))
    assert result.id == 1
    assert result.status == "done"


@pytest.mark.asyncio
async def test_get_task_raises_not_found():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    handler = GetTaskQueryHandler(task_repo=repo)
    with pytest.raises(TaskNotFound):
        await handler.handle(GetTaskQuery(task_id=99))


@pytest.mark.asyncio
async def test_get_task_context_returns_list():
    ctx_repo = AsyncMock()
    ctx_repo.get_by_task = AsyncMock(return_value=[
        ContextEntryDTO(id=1, task_id=1, type="thought", message="...", agent="reason", timestamp=0)
    ])
    handler = GetTaskContextQueryHandler(context_repo=ctx_repo)
    result = await handler.handle(GetTaskContextQuery(task_id=1))
    assert len(result) == 1
    assert result[0].type == "thought"
