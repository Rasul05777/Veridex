import pytest
from datetime import datetime
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus
from src.domain.task.events.task_events import TaskCreated, TaskCompleted


def _make_task(status: str = "queued") -> Task:
    return Task(
        id=1,
        goal="find vulns",
        target=Target("https://example.com"),
        status=TaskStatus(status),
        created_at=datetime(2026, 1, 1),
    )


def test_task_initial_status():
    task = _make_task("queued")
    assert task.status.value == "queued"


def test_mark_running():
    task = _make_task("queued")
    task.mark_running()
    assert task.status.value == "running"


def test_mark_done():
    task = _make_task("running")
    task.mark_done()
    assert task.status.value == "done"


def test_mark_error():
    task = _make_task("running")
    task.mark_error()
    assert task.status.value == "error"


def test_task_created_event_emitted():
    task = _make_task("queued")
    events = task.pull_events()
    assert any(isinstance(e, TaskCreated) for e in events)


def test_task_completed_event_emitted():
    task = _make_task("running")
    task.mark_done()
    events = task.pull_events()
    assert any(isinstance(e, TaskCompleted) for e in events)
