import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport
from src.presentation.api.main import create_app
from src.application.task.dto.task_dto import TaskDTO, ContextEntryDTO
from src.domain.task.exceptions import ScopeViolation, TaskNotFound
from datetime import datetime


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
async def client(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_post_task_returns_task_id(client):
    dto = TaskDTO(id=1, goal="find vulns", target="https://example.com", status="queued", created_at=datetime(2026, 1, 1))
    with patch("src.presentation.api.controllers.task.handlers.resolve_mediator") as mock_resolve:
        mediator = AsyncMock()
        mediator.handle_command = AsyncMock(return_value=dto)
        mock_resolve.return_value = mediator
        resp = await client.post("/task", json={"goal": "find vulns", "target": "https://example.com"})
    assert resp.status_code == 200
    assert resp.json()["task_id"] == 1


@pytest.mark.asyncio
async def test_post_task_scope_violation_returns_400(client):
    with patch("src.presentation.api.controllers.task.handlers.resolve_mediator") as mock_resolve:
        mediator = AsyncMock()
        mediator.handle_command = AsyncMock(side_effect=ScopeViolation("out of scope"))
        mock_resolve.return_value = mediator
        resp = await client.post("/task", json={"goal": "x", "target": "https://evil.com"})
    assert resp.status_code == 400
    assert "scope" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_task_not_found_returns_404(client):
    with patch("src.presentation.api.controllers.task.handlers.resolve_mediator") as mock_resolve:
        mediator = AsyncMock()
        mediator.handle_query = AsyncMock(side_effect=TaskNotFound("not found"))
        mock_resolve.return_value = mediator
        resp = await client.get("/task/9999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_task_returns_status(client):
    dto = TaskDTO(id=1, goal="x", target="https://example.com", status="done", created_at=datetime(2026, 1, 1))
    with patch("src.presentation.api.controllers.task.handlers.resolve_mediator") as mock_resolve:
        mediator = AsyncMock()
        mediator.handle_query = AsyncMock(side_effect=[dto, []])
        mock_resolve.return_value = mediator
        resp = await client.get("/task/1")
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"
