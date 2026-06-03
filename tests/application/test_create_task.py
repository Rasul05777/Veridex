import pytest
from unittest.mock import AsyncMock
from datetime import datetime
from src.application.task.commands.create_task import CreateTaskCommand, CreateTaskCommandHandler
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus
from src.domain.task.exceptions import ScopeViolation


def _make_task(task_id: int = 1) -> Task:
    task = object.__new__(Task)
    task.id = task_id
    task.goal = "find vulns"
    task.target = Target("https://example.com")
    task.status = TaskStatus("queued")
    task.created_at = datetime(2026, 1, 1)
    task._events = []
    return task


@pytest.fixture
def mock_repo():
    repo = AsyncMock()
    repo.create = AsyncMock(return_value=_make_task())
    return repo


@pytest.fixture
def mock_queue():
    q = AsyncMock()
    return q


@pytest.mark.asyncio
async def test_create_task_returns_task_dto(mock_repo, mock_queue):
    handler = CreateTaskCommandHandler(
        task_repo=mock_repo,
        task_queue=mock_queue,
        allowed_targets=["https://example.com"],
    )
    cmd = CreateTaskCommand(goal="find vulns", target="https://example.com")
    result = await handler.handle(cmd)
    assert result.id == 1
    assert result.status == "queued"
    mock_repo.create.assert_called_once_with("find vulns", "https://example.com")
    mock_queue.enqueue.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_create_task_raises_on_scope_violation(mock_repo, mock_queue):
    handler = CreateTaskCommandHandler(
        task_repo=mock_repo,
        task_queue=mock_queue,
        allowed_targets=["https://allowed.com"],
    )
    cmd = CreateTaskCommand(goal="x", target="https://evil.com")
    with pytest.raises(ScopeViolation):
        await handler.handle(cmd)
    mock_repo.create.assert_not_called()
