# Clean Architecture Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refactor Verilab from a flat module structure to Clean Architecture + DDD + CQRS + Mediator, following ibash2/base-template practices, without changing any API behaviour.

**Architecture:** Four layers (domain → application → infrastructure → presentation) with strict inward-only dependencies. LangGraph lives in `infrastructure/agent/`, triggered via `RunAgentCommand` through a Punq-wired Mediator. SQLite stays but raw aiosqlite is replaced by SQLAlchemy 2.0 async + Alembic.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy 2.0 + aiosqlite, Alembic, Punq, LangGraph, LiteLLM, structlog, pytest + pytest-asyncio

---

## File Map

### New files (create)
```
src/domain/common/__init__.py
src/domain/common/entities/__init__.py
src/domain/common/entities/entity.py
src/domain/common/entities/aggregate_root.py
src/domain/common/events/__init__.py
src/domain/common/events/event.py
src/domain/common/exceptions/__init__.py
src/domain/common/exceptions/base.py
src/domain/common/value_objects/__init__.py
src/domain/common/value_objects/base.py
src/domain/__init__.py
src/domain/task/__init__.py
src/domain/task/entities/__init__.py
src/domain/task/entities/task.py
src/domain/task/value_objects/__init__.py
src/domain/task/value_objects/target.py
src/domain/task/value_objects/task_status.py
src/domain/task/value_objects/finding.py
src/domain/task/events/__init__.py
src/domain/task/events/task_events.py
src/domain/task/exceptions.py

src/application/__init__.py
src/application/common/__init__.py
src/application/common/command.py
src/application/common/query.py
src/application/common/event.py
src/application/common/interfaces/__init__.py
src/application/common/interfaces/task_queue.py
src/application/task/__init__.py
src/application/task/dto/__init__.py
src/application/task/dto/task_dto.py
src/application/task/interfaces/__init__.py
src/application/task/interfaces/persistence/__init__.py
src/application/task/interfaces/persistence/task_repo.py
src/application/task/interfaces/persistence/task_context_repo.py
src/application/task/commands/__init__.py
src/application/task/commands/create_task.py
src/application/task/commands/run_agent.py
src/application/task/commands/update_task_status.py
src/application/task/queries/__init__.py
src/application/task/queries/get_task.py
src/application/task/queries/get_task_context.py

src/infrastructure/__init__.py
src/infrastructure/log/__init__.py
src/infrastructure/log/config.py
src/infrastructure/mediator/__init__.py
src/infrastructure/mediator/base.py
src/infrastructure/mediator/command.py
src/infrastructure/mediator/query.py
src/infrastructure/mediator/event.py
src/infrastructure/mediator/exception.py
src/infrastructure/persistence/__init__.py
src/infrastructure/persistence/db/__init__.py
src/infrastructure/persistence/db/models/__init__.py
src/infrastructure/persistence/db/models/base.py
src/infrastructure/persistence/db/models/task_model.py
src/infrastructure/persistence/db/models/context_entry_model.py
src/infrastructure/persistence/db/repositories/__init__.py
src/infrastructure/persistence/db/repositories/task_repo.py
src/infrastructure/persistence/db/repositories/context_repo.py
src/infrastructure/persistence/db/session.py
src/infrastructure/persistence/db/migrations/env.py
src/infrastructure/persistence/db/migrations/script.py.mako
src/infrastructure/persistence/db/migrations/versions/0001_initial.py
src/infrastructure/agent/__init__.py
src/infrastructure/agent/state.py
src/infrastructure/agent/routes.py
src/infrastructure/agent/build.py
src/infrastructure/agent/runner.py
src/infrastructure/agent/nodes/__init__.py
src/infrastructure/agent/nodes/planner.py
src/infrastructure/agent/nodes/reasoner.py
src/infrastructure/agent/nodes/verifier.py
src/infrastructure/safety/__init__.py
src/infrastructure/safety/scope_guard.py
src/infrastructure/safety/gates.py
src/infrastructure/tools/__init__.py
src/infrastructure/tools/gateway.py
src/infrastructure/tools/registry.py
src/infrastructure/memory/__init__.py
src/infrastructure/memory/short_term.py
src/infrastructure/init.py

src/presentation/__init__.py
src/presentation/api/__init__.py
src/presentation/api/main.py
src/presentation/api/lifespan.py
src/presentation/api/__main__.py
src/presentation/api/controllers/__init__.py
src/presentation/api/controllers/task/__init__.py
src/presentation/api/controllers/task/handlers.py
src/presentation/api/controllers/task/schemas.py
src/presentation/api/controllers/exceptions.py

src/settings/__init__.py
src/settings/config.py

alembic.ini

tests/domain/__init__.py
tests/domain/test_task.py
tests/domain/test_target.py
tests/domain/test_finding.py
tests/application/__init__.py
tests/application/test_create_task.py
tests/application/test_get_task.py
tests/application/test_run_agent.py
tests/infrastructure/__init__.py
tests/infrastructure/test_gateway.py
tests/infrastructure/test_repositories.py
tests/infrastructure/test_graph_routes.py
tests/infrastructure/test_gates.py
```

### Delete (after all tasks complete)
```
src/api.py
src/core/
src/agent/
src/graph/
src/safety/
src/tools/
src/memory/
src/__main__.py
src/__init__.py
tests/test_api.py
tests/test_config.py
tests/test_db.py
tests/test_gates.py
tests/test_gateway.py
tests/test_planner.py
tests/test_reasoner.py
tests/test_registry.py
tests/test_routes.py
tests/test_scope_guard.py
tests/test_verifier.py
```

---

## Task 1: Dependencies + settings

**Files:**
- Modify: `pyproject.toml`
- Create: `src/settings/__init__.py`, `src/settings/config.py`

- [ ] **Step 1: Add dependencies to pyproject.toml**

Replace the `[project]` dependencies section:

```toml
[project]
name = "verilab"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115",
    "uvicorn[standard]>=0.32",
    "langgraph>=0.2",
    "litellm>=1.50",
    "aiosqlite>=0.20",
    "sqlalchemy[asyncio]>=2.0",
    "alembic>=1.13",
    "punq>=0.6",
    "orjson>=3.10",
    "pydantic-settings>=2.5",
    "structlog>=24.4",
    "httpx>=0.27",
    "python-dotenv>=1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.3",
    "pytest-asyncio>=0.24",
    "pytest-mock>=3.14",
]
```

- [ ] **Step 2: Install new dependencies**

```bash
uv sync
```

Expected: resolves without errors, `sqlalchemy`, `alembic`, `punq`, `orjson` appear in `uv.lock`.

- [ ] **Step 3: Create settings module**

Create `src/settings/__init__.py` (empty).

Create `src/settings/config.py`:

```python
from functools import cached_property
from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="VERILAB_", env_file=".env", extra="ignore")

    anthropic_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("ANTHROPIC_API_KEY", "VERILAB_ANTHROPIC_API_KEY"),
    )
    openrouter_api_key: str = Field(
        default="",
        validation_alias="OPENROUTER_API_KEY",
    )
    llm_model: str = "openrouter/qwen/qwen3.7-max"
    allowed_targets: str = ""
    db_path: str = "data/verilab.db"
    max_iterations: int = 10

    @cached_property
    def allowed_targets_list(self) -> list[str]:
        return [t.strip() for t in self.allowed_targets.split(",") if t.strip()]


settings = Settings()
```

- [ ] **Step 4: Verify import**

```bash
python -c "from src.settings.config import settings; print(settings.db_path)"
```

Expected: `data/verilab.db`

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml uv.lock src/settings/
git commit -m "chore: add sqlalchemy/alembic/punq/orjson deps + settings module"
```

---

## Task 2: Domain common base classes

**Files:**
- Create: `src/domain/common/` tree

- [ ] **Step 1: Create all `__init__.py` stubs**

```bash
mkdir -p src/domain/common/entities src/domain/common/events src/domain/common/exceptions src/domain/common/value_objects
touch src/domain/__init__.py src/domain/common/__init__.py
touch src/domain/common/entities/__init__.py src/domain/common/events/__init__.py
touch src/domain/common/exceptions/__init__.py src/domain/common/value_objects/__init__.py
```

- [ ] **Step 2: Write failing test**

Create `tests/domain/__init__.py` (empty).

Create `tests/domain/test_domain_base.py`:

```python
from src.domain.common.entities.entity import Entity
from src.domain.common.entities.aggregate_root import AggregateRoot
from src.domain.common.value_objects.base import ValueObject
from src.domain.common.exceptions.base import DomainException
from dataclasses import dataclass


def test_entity_equality_by_id():
    @dataclass
    class SampleEntity(Entity):
        id: int
        name: str

    a = SampleEntity(id=1, name="a")
    b = SampleEntity(id=1, name="b")
    assert a == b


def test_value_object_equality_by_value():
    @dataclass(frozen=True)
    class SampleVO(ValueObject):
        value: str

    assert SampleVO("x") == SampleVO("x")
    assert SampleVO("x") != SampleVO("y")


def test_domain_exception_is_exception():
    exc = DomainException("oops")
    assert isinstance(exc, Exception)
```

- [ ] **Step 3: Run test — expect FAIL**

```bash
python -m pytest tests/domain/test_domain_base.py -v
```

Expected: `ImportError` or `ModuleNotFoundError`.

- [ ] **Step 4: Implement base classes**

Create `src/domain/common/exceptions/base.py`:

```python
class DomainException(Exception):
    pass
```

Create `src/domain/common/value_objects/base.py`:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ValueObject:
    pass
```

Create `src/domain/common/entities/entity.py`:

```python
from dataclasses import dataclass


@dataclass
class Entity:
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id  # type: ignore[attr-defined]

    def __hash__(self) -> int:
        return hash(self.id)  # type: ignore[attr-defined]
```

Create `src/domain/common/events/event.py`:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    pass
```

Create `src/domain/common/entities/aggregate_root.py`:

```python
from abc import ABC
from dataclasses import dataclass, field
from src.domain.common.entities.entity import Entity
from src.domain.common.events.event import Event


@dataclass
class AggregateRoot(Entity, ABC):
    _events: list[Event] = field(default_factory=list, init=False, repr=False, hash=False, compare=False)

    def pull_events(self) -> list[Event]:
        events = list(self._events)
        self._events.clear()
        return events
```

- [ ] **Step 5: Run test — expect PASS**

```bash
python -m pytest tests/domain/test_domain_base.py -v
```

Expected: 3 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add src/domain/ tests/domain/
git commit -m "feat: domain common base classes (Entity, AggregateRoot, ValueObject, Event)"
```

---

## Task 3: Task domain — value objects + exceptions

**Files:**
- Create: `src/domain/task/value_objects/`, `src/domain/task/exceptions.py`

- [ ] **Step 1: Create directory stubs**

```bash
mkdir -p src/domain/task/value_objects src/domain/task/events src/domain/task/entities
touch src/domain/task/__init__.py
touch src/domain/task/value_objects/__init__.py src/domain/task/events/__init__.py src/domain/task/entities/__init__.py
```

- [ ] **Step 2: Write failing tests**

Create `tests/domain/test_target.py`:

```python
import pytest
from src.domain.task.value_objects.target import Target
from src.domain.task.exceptions import ScopeViolation


def test_target_validate_passes_when_in_allowed():
    t = Target("https://example.com")
    t.validate(["https://example.com", "https://other.com"])  # no exception


def test_target_validate_raises_when_not_in_allowed():
    t = Target("https://evil.com")
    with pytest.raises(ScopeViolation, match="evil.com"):
        t.validate(["https://example.com"])


def test_target_equality():
    assert Target("https://a.com") == Target("https://a.com")
    assert Target("https://a.com") != Target("https://b.com")
```

Create `tests/domain/test_finding.py`:

```python
from src.domain.task.value_objects.finding import Finding


def test_finding_is_immutable():
    f = Finding(severity="high", title="XSS", description="found xss", tool="nikto")
    import pytest
    with pytest.raises(Exception):
        f.severity = "low"  # type: ignore


def test_finding_equality():
    f1 = Finding(severity="high", title="XSS", description="d", tool="nikto")
    f2 = Finding(severity="high", title="XSS", description="d", tool="nikto")
    assert f1 == f2
```

- [ ] **Step 3: Run — expect FAIL**

```bash
python -m pytest tests/domain/test_target.py tests/domain/test_finding.py -v
```

Expected: `ModuleNotFoundError`.

- [ ] **Step 4: Implement**

Create `src/domain/task/exceptions.py`:

```python
from src.domain.common.exceptions.base import DomainException


class ScopeViolation(DomainException):
    pass


class TaskNotFound(DomainException):
    pass
```

Create `src/domain/task/value_objects/target.py`:

```python
from dataclasses import dataclass
from src.domain.common.value_objects.base import ValueObject
from src.domain.task.exceptions import ScopeViolation


@dataclass(frozen=True)
class Target(ValueObject):
    value: str

    def validate(self, allowed: list[str]) -> None:
        if self.value not in allowed:
            raise ScopeViolation(f"Target '{self.value}' is not in allowed scope: {allowed}")
```

Create `src/domain/task/value_objects/task_status.py`:

```python
from dataclasses import dataclass
from src.domain.common.value_objects.base import ValueObject

QUEUED = "queued"
RUNNING = "running"
DONE = "done"
ERROR = "error"


@dataclass(frozen=True)
class TaskStatus(ValueObject):
    value: str

    def __post_init__(self) -> None:
        if self.value not in (QUEUED, RUNNING, DONE, ERROR):
            raise ValueError(f"Invalid TaskStatus: {self.value}")
```

Create `src/domain/task/value_objects/finding.py`:

```python
from dataclasses import dataclass
from src.domain.common.value_objects.base import ValueObject


@dataclass(frozen=True)
class Finding(ValueObject):
    severity: str
    title: str
    description: str
    tool: str
```

- [ ] **Step 5: Run — expect PASS**

```bash
python -m pytest tests/domain/test_target.py tests/domain/test_finding.py -v
```

Expected: 5 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add src/domain/task/ tests/domain/test_target.py tests/domain/test_finding.py
git commit -m "feat: Task domain value objects (Target, TaskStatus, Finding) + exceptions"
```

---

## Task 4: Task domain — entity + events

**Files:**
- Create: `src/domain/task/entities/task.py`, `src/domain/task/events/task_events.py`

- [ ] **Step 1: Write failing test**

Create `tests/domain/test_task.py`:

```python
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
```

- [ ] **Step 2: Run — expect FAIL**

```bash
python -m pytest tests/domain/test_task.py -v
```

Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Implement events**

Create `src/domain/task/events/task_events.py`:

```python
from dataclasses import dataclass
from src.domain.common.events.event import Event


@dataclass(frozen=True)
class TaskCreated(Event):
    task_id: int
    goal: str
    target: str


@dataclass(frozen=True)
class TaskCompleted(Event):
    task_id: int


@dataclass(frozen=True)
class FindingReported(Event):
    task_id: int
    severity: str
    title: str
```

- [ ] **Step 4: Implement Task entity**

Create `src/domain/task/entities/task.py`:

```python
from dataclasses import dataclass
from datetime import datetime
from src.domain.common.entities.aggregate_root import AggregateRoot
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus, RUNNING, DONE, ERROR
from src.domain.task.events.task_events import TaskCreated, TaskCompleted


@dataclass
class Task(AggregateRoot):
    id: int
    goal: str
    target: Target
    status: TaskStatus
    created_at: datetime

    def __post_init__(self) -> None:
        self._events.append(TaskCreated(
            task_id=self.id,
            goal=self.goal,
            target=self.target.value,
        ))

    def mark_running(self) -> None:
        self.status = TaskStatus(RUNNING)

    def mark_done(self) -> None:
        self.status = TaskStatus(DONE)
        self._events.append(TaskCompleted(task_id=self.id))

    def mark_error(self) -> None:
        self.status = TaskStatus(ERROR)
```

- [ ] **Step 5: Run — expect PASS**

```bash
python -m pytest tests/domain/ -v
```

Expected: all domain tests PASS.

- [ ] **Step 6: Commit**

```bash
git add src/domain/task/ tests/domain/test_task.py
git commit -m "feat: Task aggregate root with state transitions and domain events"
```

---

## Task 5: Application layer — interfaces + DTOs

**Files:**
- Create: `src/application/` tree (commands, queries, interfaces, DTOs)

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p src/application/common/interfaces
mkdir -p src/application/task/commands src/application/task/queries
mkdir -p src/application/task/dto
mkdir -p src/application/task/interfaces/persistence
touch src/application/__init__.py src/application/common/__init__.py
touch src/application/common/interfaces/__init__.py
touch src/application/task/__init__.py src/application/task/commands/__init__.py
touch src/application/task/queries/__init__.py src/application/task/dto/__init__.py
touch src/application/task/interfaces/__init__.py src/application/task/interfaces/persistence/__init__.py
```

- [ ] **Step 2: Create base Command/Query abstractions**

Create `src/application/common/command.py`:

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

CT = TypeVar("CT", bound="Command")
CR = TypeVar("CR", bound=Any)


@dataclass(frozen=True)
class Command(ABC):
    pass


@dataclass(frozen=True)
class CommandHandler(ABC, Generic[CT, CR]):
    @abstractmethod
    async def handle(self, command: CT) -> CR: ...
```

Create `src/application/common/query.py`:

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

QT = TypeVar("QT", bound="Query")
QR = TypeVar("QR", bound=Any)


@dataclass(frozen=True)
class Query(ABC):
    pass


@dataclass(frozen=True)
class QueryHandler(ABC, Generic[QT, QR]):
    @abstractmethod
    async def handle(self, query: QT) -> QR: ...
```

Create `src/application/common/event.py`:

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generic, TypeVar
from src.domain.common.events.event import Event

ET = TypeVar("ET", bound=Event)


@dataclass(frozen=True)
class EventHandler(ABC, Generic[ET]):
    @abstractmethod
    async def handle(self, event: ET) -> Any: ...
```

- [ ] **Step 3: Create TaskQueue interface**

Create `src/application/common/interfaces/task_queue.py`:

```python
from typing import Protocol


class TaskQueue(Protocol):
    async def enqueue(self, task_id: int) -> None: ...
```

- [ ] **Step 4: Create DTOs**

Create `src/application/task/dto/task_dto.py`:

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TaskDTO:
    id: int
    goal: str
    target: str
    status: str
    created_at: datetime


@dataclass(frozen=True)
class ContextEntryDTO:
    id: int
    task_id: int
    type: str
    message: str
    agent: str
    timestamp: int
```

- [ ] **Step 5: Create repository interfaces**

Create `src/application/task/interfaces/persistence/task_repo.py`:

```python
from typing import Protocol
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.task_status import TaskStatus


class TaskRepo(Protocol):
    async def create(self, goal: str, target: str) -> Task: ...
    async def get_by_id(self, task_id: int) -> Task | None: ...
    async def update_status(self, task_id: int, status: TaskStatus) -> None: ...
```

Create `src/application/task/interfaces/persistence/task_context_repo.py`:

```python
from typing import Protocol
from src.application.task.dto.task_dto import ContextEntryDTO


class TaskContextRepo(Protocol):
    async def save(self, task_id: int, type_: str, message: str, agent: str) -> None: ...
    async def get_by_task(self, task_id: int) -> list[ContextEntryDTO]: ...
```

- [ ] **Step 6: Verify imports**

```bash
python -c "
from src.application.common.command import Command, CommandHandler
from src.application.common.query import Query, QueryHandler
from src.application.task.dto.task_dto import TaskDTO, ContextEntryDTO
from src.application.task.interfaces.persistence.task_repo import TaskRepo
from src.application.task.interfaces.persistence.task_context_repo import TaskContextRepo
from src.application.common.interfaces.task_queue import TaskQueue
print('OK')
"
```

Expected: `OK`

- [ ] **Step 7: Commit**

```bash
git add src/application/
git commit -m "feat: application layer — Command/Query base, DTOs, repository interfaces, TaskQueue"
```

---

## Task 6: Application commands + query handlers

**Files:**
- Create: `src/application/task/commands/*.py`, `src/application/task/queries/*.py`

- [ ] **Step 1: Write failing tests**

Create `tests/application/__init__.py` (empty).

Create `tests/application/test_create_task.py`:

```python
import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
from src.application.task.commands.create_task import CreateTaskCommand, CreateTaskCommandHandler
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus
from src.domain.task.exceptions import ScopeViolation


def _make_task(task_id: int = 1) -> Task:
    return Task(
        id=task_id,
        goal="find vulns",
        target=Target("https://example.com"),
        status=TaskStatus("queued"),
        created_at=datetime(2026, 1, 1),
    )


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
```

Create `tests/application/test_get_task.py`:

```python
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
    return Task(
        id=1,
        goal="find vulns",
        target=Target("https://example.com"),
        status=TaskStatus("done"),
        created_at=datetime(2026, 1, 1),
    )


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
```

- [ ] **Step 2: Run — expect FAIL**

```bash
python -m pytest tests/application/ -v
```

Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Implement commands**

Create `src/application/task/commands/create_task.py`:

```python
from dataclasses import dataclass
from src.application.common.command import Command, CommandHandler
from src.application.task.dto.task_dto import TaskDTO
from src.application.task.interfaces.persistence.task_repo import TaskRepo
from src.application.common.interfaces.task_queue import TaskQueue
from src.domain.task.value_objects.target import Target


@dataclass(frozen=True)
class CreateTaskCommand(Command):
    goal: str
    target: str


@dataclass
class CreateTaskCommandHandler(CommandHandler):
    task_repo: TaskRepo
    task_queue: TaskQueue
    allowed_targets: list[str]

    async def handle(self, command: CreateTaskCommand) -> TaskDTO:
        Target(command.target).validate(self.allowed_targets)
        task = await self.task_repo.create(command.goal, command.target)
        await self.task_queue.enqueue(task.id)
        return TaskDTO(
            id=task.id,
            goal=task.goal,
            target=task.target.value,
            status=task.status.value,
            created_at=task.created_at,
        )
```

Create `src/application/task/commands/run_agent.py`:

```python
from dataclasses import dataclass
from typing import Protocol
from src.application.common.command import Command, CommandHandler


class AgentRunner(Protocol):
    async def run(self, task_id: int) -> None: ...


@dataclass(frozen=True)
class RunAgentCommand(Command):
    task_id: int


@dataclass
class RunAgentCommandHandler(CommandHandler):
    agent_runner: AgentRunner

    async def handle(self, command: RunAgentCommand) -> None:
        await self.agent_runner.run(command.task_id)
```

Create `src/application/task/commands/update_task_status.py`:

```python
from dataclasses import dataclass
from src.application.common.command import Command, CommandHandler
from src.application.task.interfaces.persistence.task_repo import TaskRepo
from src.domain.task.value_objects.task_status import TaskStatus


@dataclass(frozen=True)
class UpdateTaskStatusCommand(Command):
    task_id: int
    status: str


@dataclass
class UpdateTaskStatusCommandHandler(CommandHandler):
    task_repo: TaskRepo

    async def handle(self, command: UpdateTaskStatusCommand) -> None:
        await self.task_repo.update_status(command.task_id, TaskStatus(command.status))
```

- [ ] **Step 4: Implement queries**

Create `src/application/task/queries/get_task.py`:

```python
from dataclasses import dataclass
from src.application.common.query import Query, QueryHandler
from src.application.task.dto.task_dto import TaskDTO
from src.application.task.interfaces.persistence.task_repo import TaskRepo
from src.domain.task.exceptions import TaskNotFound


@dataclass(frozen=True)
class GetTaskQuery(Query):
    task_id: int


@dataclass
class GetTaskQueryHandler(QueryHandler):
    task_repo: TaskRepo

    async def handle(self, query: GetTaskQuery) -> TaskDTO:
        task = await self.task_repo.get_by_id(query.task_id)
        if task is None:
            raise TaskNotFound(f"Task {query.task_id} not found")
        return TaskDTO(
            id=task.id,
            goal=task.goal,
            target=task.target.value,
            status=task.status.value,
            created_at=task.created_at,
        )
```

Create `src/application/task/queries/get_task_context.py`:

```python
from dataclasses import dataclass
from src.application.common.query import Query, QueryHandler
from src.application.task.dto.task_dto import ContextEntryDTO
from src.application.task.interfaces.persistence.task_context_repo import TaskContextRepo


@dataclass(frozen=True)
class GetTaskContextQuery(Query):
    task_id: int


@dataclass
class GetTaskContextQueryHandler(QueryHandler):
    context_repo: TaskContextRepo

    async def handle(self, query: GetTaskContextQuery) -> list[ContextEntryDTO]:
        return await self.context_repo.get_by_task(query.task_id)
```

- [ ] **Step 5: Run — expect PASS**

```bash
python -m pytest tests/application/ -v
```

Expected: all application tests PASS.

- [ ] **Step 6: Commit**

```bash
git add src/application/task/ tests/application/
git commit -m "feat: application commands and query handlers with tests"
```

---

## Task 7: Infrastructure — logging + safety + tools + memory

These modules are copied with minimal changes (just updated import paths).

**Files:**
- Create: `src/infrastructure/log/`, `src/infrastructure/safety/`, `src/infrastructure/tools/`, `src/infrastructure/memory/`

- [ ] **Step 1: Create stubs + copy logging**

```bash
mkdir -p src/infrastructure/log src/infrastructure/safety src/infrastructure/tools src/infrastructure/memory
touch src/infrastructure/__init__.py
touch src/infrastructure/log/__init__.py src/infrastructure/safety/__init__.py
touch src/infrastructure/tools/__init__.py src/infrastructure/memory/__init__.py
```

Create `src/infrastructure/log/config.py`:

```python
import structlog


def configure_logging(level: str = "INFO") -> None:
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(),
    )


def get_logger(name: str = "verilab"):
    return structlog.get_logger(name)
```

- [ ] **Step 2: Copy safety**

Create `src/infrastructure/safety/scope_guard.py`:

```python
from src.domain.task.exceptions import ScopeViolation


def check_target(target: str, allowed: list[str]) -> None:
    if target not in allowed:
        raise ScopeViolation(f"Target '{target}' is not in allowed scope: {allowed}")
```

Create `src/infrastructure/safety/gates.py`:

```python
import time
from collections import deque


class ToolNotAllowed(Exception):
    pass


class AllowedToolsGate:
    def __init__(self, allowed: set[str]) -> None:
        self._allowed = allowed

    def check(self, tool_name: str) -> None:
        if tool_name not in self._allowed:
            raise ToolNotAllowed(f"Tool '{tool_name}' is not in allowlist")


class RateLimiter:
    def __init__(self, calls_per_minute: int = 30) -> None:
        self._limit = calls_per_minute
        self._window = 60.0
        self._calls: deque[float] = deque()

    def check(self) -> None:
        now = time.monotonic()
        cutoff = now - self._window
        while self._calls and self._calls[0] < cutoff:
            self._calls.popleft()
        if len(self._calls) >= self._limit:
            raise RuntimeError(f"Tool gateway rate limit exceeded ({self._limit}/min)")
        self._calls.append(now)
```

- [ ] **Step 3: Copy tools**

Create `src/infrastructure/tools/registry.py` — identical to `src/tools/registry.py` (no import changes needed, it's self-contained):

```python
from dataclasses import dataclass


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict


TOOL_REGISTRY: dict[str, Tool] = {
    "execute_command": Tool(
        name="execute_command",
        description=(
            "Execute a shell command in a containerized security tool backend. "
            "Use this to run scans, enumerate targets, and discover vulnerabilities."
        ),
        parameters={
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to execute"},
                "backend": {
                    "type": "string",
                    "enum": ["kali", "nuclei", "nmap", "semgrep", "trufflehog"],
                    "description": (
                        "Container to run in: kali=general pentest, nuclei=CVE scanner, "
                        "nmap=port scanner, semgrep=SAST, trufflehog=secrets"
                    ),
                },
                "timeout": {
                    "type": "integer",
                    "description": "Max seconds to wait for command (default 300)",
                    "default": 300,
                },
            },
            "required": ["command", "backend"],
        },
    ),
    "list_backends": Tool(
        name="list_backends",
        description="List all available security tool backends with their capabilities.",
        parameters={"type": "object", "properties": {}, "required": []},
    ),
    "report_finding": Tool(
        name="report_finding",
        description=(
            "Record a discovered vulnerability or security finding. "
            "Call this whenever you identify a concrete issue."
        ),
        parameters={
            "type": "object",
            "properties": {
                "severity": {"type": "string", "enum": ["critical", "high", "medium", "low", "info"]},
                "title": {"type": "string", "description": "Short vulnerability title"},
                "description": {"type": "string", "description": "Detailed description and evidence"},
                "tool": {"type": "string", "description": "Tool that discovered this finding"},
            },
            "required": ["severity", "title", "description", "tool"],
        },
    ),
}


def to_openai_tools() -> list[dict]:
    return [
        {
            "type": "function",
            "function": {"name": t.name, "description": t.description, "parameters": t.parameters},
        }
        for t in TOOL_REGISTRY.values()
    ]
```

Create `src/infrastructure/tools/gateway.py` — identical to `src/tools/gateway.py`:

```python
import subprocess

BACKENDS: dict[str, dict] = {
    "kali": {
        "container": "verilab-kali",
        "shell": "bash",
        "desc": "General pentest toolkit (nikto, sqlmap, gobuster, ffuf, hydra, whois, curl)",
        "tools": ["nikto", "sqlmap", "gobuster", "ffuf", "hydra", "whois", "curl", "wget"],
    },
    "nuclei": {"container": "verilab-nuclei", "shell": "sh", "desc": "CVE template scanner", "tools": ["nuclei"]},
    "nmap": {"container": "verilab-nmap", "shell": "sh", "desc": "Network and port scanner", "tools": ["nmap"]},
    "semgrep": {"container": "verilab-semgrep", "shell": "sh", "desc": "SAST static code analysis", "tools": ["semgrep"]},
    "trufflehog": {"container": "verilab-trufflehog", "shell": "sh", "desc": "Secrets and token leak detection", "tools": ["trufflehog"]},
}


def execute(command: str, backend: str = "kali", timeout: int = 300) -> str:
    cfg = BACKENDS.get(backend)
    if not cfg:
        return f"Unknown backend '{backend}'. Available: {list(BACKENDS)}"
    result = subprocess.run(
        ["docker", "exec", cfg["container"], cfg["shell"], "-c", command],
        capture_output=True, text=True, timeout=timeout,
    )
    return result.stdout + result.stderr


def list_backends() -> dict[str, dict]:
    return {k: {"desc": v["desc"], "tools": v["tools"]} for k, v in BACKENDS.items()}
```

- [ ] **Step 4: Copy memory**

Create `src/infrastructure/memory/short_term.py`:

```python
from threading import Lock


class Scratchpad:
    def __init__(self) -> None:
        self._data: dict[int, dict] = {}
        self._lock = Lock()

    def set(self, task_id: int, key: str, value: object) -> None:
        with self._lock:
            self._data.setdefault(task_id, {})[key] = value

    def get(self, task_id: int, key: str, default=None):
        with self._lock:
            return self._data.get(task_id, {}).get(key, default)

    def clear(self, task_id: int) -> None:
        with self._lock:
            self._data.pop(task_id, None)


scratchpad = Scratchpad()
```

- [ ] **Step 5: Write + run infrastructure safety/tools tests**

Create `tests/infrastructure/__init__.py` (empty).

Create `tests/infrastructure/test_gates.py`:

```python
import pytest
from src.infrastructure.safety.gates import AllowedToolsGate, RateLimiter, ToolNotAllowed


def test_allowed_tool_passes():
    gate = AllowedToolsGate(allowed={"execute_command", "list_backends", "report_finding"})
    gate.check("execute_command")


def test_forbidden_tool_raises():
    gate = AllowedToolsGate(allowed={"execute_command"})
    with pytest.raises(ToolNotAllowed, match="rm_rf"):
        gate.check("rm_rf")


def test_rate_limiter_allows_within_limit():
    limiter = RateLimiter(calls_per_minute=60)
    for _ in range(5):
        limiter.check()


def test_rate_limiter_blocks_over_limit():
    limiter = RateLimiter(calls_per_minute=2)
    limiter.check()
    limiter.check()
    with pytest.raises(Exception, match="rate limit"):
        limiter.check()
```

Create `tests/infrastructure/test_gateway.py`:

```python
import pytest
from unittest.mock import patch, MagicMock
from src.infrastructure.tools.gateway import execute, list_backends


def test_execute_unknown_backend():
    result = execute("ls", backend="unknown")
    assert "Unknown backend" in result


def test_execute_runs_docker_command(mocker):
    mock_result = MagicMock()
    mock_result.stdout = "scan output\n"
    mock_result.stderr = ""
    mocker.patch("src.infrastructure.tools.gateway.subprocess.run", return_value=mock_result)
    result = execute("nmap -sV target", backend="nmap")
    assert result == "scan output\n"


def test_list_backends_returns_desc_and_tools():
    backends = list_backends()
    assert "kali" in backends
    assert "desc" in backends["kali"]
    assert "tools" in backends["kali"]
    assert "container" not in backends["kali"]
```

```bash
python -m pytest tests/infrastructure/test_gates.py tests/infrastructure/test_gateway.py -v
```

Expected: 7 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add src/infrastructure/log/ src/infrastructure/safety/ src/infrastructure/tools/ src/infrastructure/memory/ tests/infrastructure/test_gates.py tests/infrastructure/test_gateway.py
git commit -m "feat: infrastructure log, safety, tools, memory modules"
```

---

## Task 8: Infrastructure — SQLAlchemy models + Alembic

**Files:**
- Create: `src/infrastructure/persistence/db/models/`, `alembic.ini`, migrations

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p src/infrastructure/persistence/db/models
mkdir -p src/infrastructure/persistence/db/repositories
mkdir -p src/infrastructure/persistence/db/migrations/versions
touch src/infrastructure/persistence/__init__.py
touch src/infrastructure/persistence/db/__init__.py
touch src/infrastructure/persistence/db/models/__init__.py
touch src/infrastructure/persistence/db/repositories/__init__.py
```

- [ ] **Step 2: Create SQLAlchemy models**

Create `src/infrastructure/persistence/db/models/base.py`:

```python
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
```

Create `src/infrastructure/persistence/db/models/task_model.py`:

```python
from datetime import datetime
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from src.infrastructure.persistence.db.models.base import Base


class TaskModel(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    goal: Mapped[str] = mapped_column(String, nullable=False)
    target: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="queued")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
```

Create `src/infrastructure/persistence/db/models/context_entry_model.py`:

```python
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from src.infrastructure.persistence.db.models.base import Base


class ContextEntryModel(Base):
    __tablename__ = "context"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(Integer, ForeignKey("tasks.id"), nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    message: Mapped[str] = mapped_column(String, nullable=False)
    agent: Mapped[str] = mapped_column(String, nullable=False)
    timestamp: Mapped[int] = mapped_column(Integer, nullable=False)
```

- [ ] **Step 3: Create session factory**

Create `src/infrastructure/persistence/db/session.py`:

```python
import os
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from src.settings.config import settings


def make_engine(db_path: str | None = None):
    path = db_path or settings.db_path
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    url = f"sqlite+aiosqlite:///{path}"
    return create_async_engine(url, echo=False)


def make_session_factory(db_path: str | None = None) -> async_sessionmaker[AsyncSession]:
    engine = make_engine(db_path)
    return async_sessionmaker(engine, expire_on_commit=False)
```

- [ ] **Step 4: Create Alembic config**

Create `alembic.ini` at project root:

```ini
[alembic]
script_location = src/infrastructure/persistence/db/migrations
sqlalchemy.url = sqlite+aiosqlite:///data/verilab.db

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

- [ ] **Step 5: Create Alembic env.py**

Create `src/infrastructure/persistence/db/migrations/env.py`:

```python
import asyncio
from logging.config import fileConfig
from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine
from src.infrastructure.persistence.db.models.base import Base
from src.infrastructure.persistence.db.models.task_model import TaskModel
from src.infrastructure.persistence.db.models.context_entry_model import ContextEntryModel

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    url = config.get_main_option("sqlalchemy.url")
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.run_sync(do_run_migrations)
    await engine.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

Create `src/infrastructure/persistence/db/migrations/script.py.mako`:

```
"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
```

Create `src/infrastructure/persistence/db/migrations/versions/0001_initial.py`:

```python
"""initial schema

Revision ID: 0001
Revises: 
Create Date: 2026-06-03

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tasks",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("goal", sa.String, nullable=False),
        sa.Column("target", sa.String, nullable=False),
        sa.Column("status", sa.String, nullable=False, server_default="queued"),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )
    op.create_table(
        "context",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("task_id", sa.Integer, sa.ForeignKey("tasks.id"), nullable=False),
        sa.Column("type", sa.String, nullable=False),
        sa.Column("message", sa.String, nullable=False),
        sa.Column("agent", sa.String, nullable=False),
        sa.Column("timestamp", sa.Integer, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("context")
    op.drop_table("tasks")
```

- [ ] **Step 6: Write + run repository tests**

Create `tests/infrastructure/test_repositories.py`:

```python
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
    async with session_factory() as session:
        repo = SqlAlchemyTaskRepo(session)
        task = await repo.create("x", "https://example.com")
        await repo.update_status(task.id, TaskStatus("running"))

    async with session_factory() as session:
        repo = SqlAlchemyTaskRepo(session)
        task = await repo.get_by_id(task.id)
        assert task.status.value == "running"


@pytest.mark.asyncio
async def test_save_and_get_context(session_factory):
    async with session_factory() as session:
        task_repo = SqlAlchemyTaskRepo(session)
        task = await task_repo.create("x", "https://example.com")

    async with session_factory() as session:
        ctx_repo = SqlAlchemyContextRepo(session)
        await ctx_repo.save(task.id, "thought", "I will scan.", "reason")
        entries = await ctx_repo.get_by_task(task.id)
        assert len(entries) == 1
        assert entries[0].type == "thought"
        assert entries[0].message == "I will scan."
```

- [ ] **Step 7: Implement repositories**

Create `src/infrastructure/persistence/db/repositories/task_repo.py`:

```python
import time
from dataclasses import dataclass
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus
from src.infrastructure.persistence.db.models.task_model import TaskModel


@dataclass
class SqlAlchemyTaskRepo:
    session: AsyncSession

    async def create(self, goal: str, target: str) -> Task:
        model = TaskModel(goal=goal, target=target, status="queued", created_at=datetime.utcnow())
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, task_id: int) -> Task | None:
        result = await self.session.execute(select(TaskModel).where(TaskModel.id == task_id))
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def update_status(self, task_id: int, status: TaskStatus) -> None:
        result = await self.session.execute(select(TaskModel).where(TaskModel.id == task_id))
        model = result.scalar_one_or_none()
        if model:
            model.status = status.value
            await self.session.commit()

    def _to_domain(self, model: TaskModel) -> Task:
        task = object.__new__(Task)
        task.id = model.id
        task.goal = model.goal
        task.target = Target(model.target)
        task.status = TaskStatus(model.status)
        task.created_at = model.created_at
        task._events = []
        return task
```

Create `src/infrastructure/persistence/db/repositories/context_repo.py`:

```python
import time
from dataclasses import dataclass
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.application.task.dto.task_dto import ContextEntryDTO
from src.infrastructure.persistence.db.models.context_entry_model import ContextEntryModel


@dataclass
class SqlAlchemyContextRepo:
    session: AsyncSession

    async def save(self, task_id: int, type_: str, message: str, agent: str) -> None:
        model = ContextEntryModel(
            task_id=task_id,
            type=type_,
            message=message[:4096],
            agent=agent,
            timestamp=int(time.time()),
        )
        self.session.add(model)
        await self.session.commit()

    async def get_by_task(self, task_id: int) -> list[ContextEntryDTO]:
        result = await self.session.execute(
            select(ContextEntryModel)
            .where(ContextEntryModel.task_id == task_id)
            .order_by(ContextEntryModel.timestamp)
        )
        models = result.scalars().all()
        return [
            ContextEntryDTO(
                id=m.id,
                task_id=m.task_id,
                type=m.type,
                message=m.message,
                agent=m.agent,
                timestamp=m.timestamp,
            )
            for m in models
        ]
```

- [ ] **Step 8: Run repository tests**

```bash
python -m pytest tests/infrastructure/test_repositories.py -v
```

Expected: 4 tests PASS.

- [ ] **Step 9: Commit**

```bash
git add src/infrastructure/persistence/ alembic.ini tests/infrastructure/test_repositories.py
git commit -m "feat: SQLAlchemy models, repositories, Alembic migrations"
```

---

## Task 9: Infrastructure — Mediator

**Files:**
- Create: `src/infrastructure/mediator/`

- [ ] **Step 1: Create mediator modules**

Create `src/infrastructure/mediator/exception.py`:

```python
from typing import Type


class CommandHandlersNotRegisteredException(Exception):
    def __init__(self, command_type: Type) -> None:
        super().__init__(f"No handlers registered for command: {command_type.__name__}")


class QueryHandlerNotRegisteredException(Exception):
    def __init__(self, query_type: Type) -> None:
        super().__init__(f"No handler registered for query: {query_type.__name__}")
```

Create `src/infrastructure/mediator/event.py`:

```python
from abc import ABC, abstractmethod
from typing import Any, Iterable
from src.domain.common.events.event import Event


class EventMediator(ABC):
    @abstractmethod
    async def publish(self, events: Iterable[Event]) -> Iterable[Any]: ...
```

Create `src/infrastructure/mediator/command.py`:

```python
from abc import ABC, abstractmethod
from typing import Any
from src.application.common.command import Command


class CommandMediator(ABC):
    @abstractmethod
    async def handle_command(self, command: Command) -> Any: ...
```

Create `src/infrastructure/mediator/query.py`:

```python
from abc import ABC, abstractmethod
from typing import Any
from src.application.common.query import Query


class QueryMediator(ABC):
    @abstractmethod
    async def handle_query(self, query: Query) -> Any: ...
```

Create `src/infrastructure/mediator/base.py`:

```python
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Type
from src.application.common.command import Command, CommandHandler
from src.application.common.query import Query, QueryHandler
from src.domain.common.events.event import Event
from src.infrastructure.mediator.command import CommandMediator
from src.infrastructure.mediator.event import EventMediator
from src.infrastructure.mediator.exception import (
    CommandHandlersNotRegisteredException,
    QueryHandlerNotRegisteredException,
)
from src.infrastructure.mediator.query import QueryMediator


@dataclass
class Mediator(EventMediator, QueryMediator, CommandMediator):
    _command_handlers: dict[Type[Command], CommandHandler] = field(
        default_factory=dict, init=False
    )
    _query_handlers: dict[Type[Query], QueryHandler] = field(
        default_factory=dict, init=False
    )

    def register_command(self, command: Type[Command], handler: CommandHandler) -> None:
        self._command_handlers[command] = handler

    def register_query(self, query: Type[Query], handler: QueryHandler) -> None:
        self._query_handlers[query] = handler

    async def handle_command(self, command: Command) -> Any:
        handler = self._command_handlers.get(command.__class__)
        if not handler:
            raise CommandHandlersNotRegisteredException(command.__class__)
        return await handler.handle(command)

    async def handle_query(self, query: Query) -> Any:
        handler = self._query_handlers.get(query.__class__)
        if not handler:
            raise QueryHandlerNotRegisteredException(query.__class__)
        return await handler.handle(query)

    async def publish(self, events) -> list:
        return []
```

- [ ] **Step 2: Verify import**

```bash
python -c "from src.infrastructure.mediator.base import Mediator; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add src/infrastructure/mediator/
git commit -m "feat: infrastructure Mediator (Command/Query/Event routing)"
```

---

## Task 10: Infrastructure — LangGraph agent + AgentRunner

**Files:**
- Create: `src/infrastructure/agent/`

- [ ] **Step 1: Create agent directory**

```bash
mkdir -p src/infrastructure/agent/nodes
touch src/infrastructure/agent/__init__.py src/infrastructure/agent/nodes/__init__.py
```

- [ ] **Step 2: Copy state + routes**

Create `src/infrastructure/agent/state.py`:

```python
import operator
from typing import TypedDict, Annotated


class AgentState(TypedDict):
    task_id: int
    goal: str
    target: str
    plan: list[str]
    messages: Annotated[list[dict], operator.add]
    findings: Annotated[list[dict], operator.add]
    verified: bool
    iterations: int
    max_iterations: int
```

Create `src/infrastructure/agent/routes.py`:

```python
from src.infrastructure.agent.state import AgentState


def after_reason(state: AgentState) -> str:
    if state["iterations"] >= state["max_iterations"]:
        return "verify"
    last = state["messages"][-1] if state["messages"] else {}
    if last.get("tool_calls"):
        return "tool_call"
    return "verify"


def after_verify(state: AgentState) -> str:
    if state["verified"] or state["iterations"] >= state["max_iterations"]:
        return "__end__"
    return "reason"
```

- [ ] **Step 3: Create LLM helper**

Create `src/infrastructure/agent/nodes/llm.py`:

```python
import os
import litellm
from src.settings.config import settings

litellm.drop_params = True


def chat(messages: list[dict], tools: list[dict] | None = None) -> dict:
    os.environ.setdefault("OPENROUTER_API_KEY", settings.openrouter_api_key)
    kwargs: dict = {"model": settings.llm_model, "messages": messages}
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"
    response = litellm.completion(**kwargs)
    msg = response.choices[0].message
    result: dict = {"role": msg.role, "content": msg.content or ""}
    if msg.tool_calls:
        result["tool_calls"] = [
            {"id": tc.id, "type": "function", "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
            for tc in msg.tool_calls
        ]
    return result
```

- [ ] **Step 4: Copy agent nodes**

Create `src/infrastructure/agent/nodes/planner.py`:

```python
import json
import re
from src.infrastructure.agent.nodes.llm import chat

_SYSTEM = (
    "You are a security assessment planner. "
    "Given a goal and a target, produce a numbered list of specific, actionable scanning subtasks. "
    "Return ONLY a valid JSON array of strings, nothing else."
)


def plan(goal: str, target: str) -> list[str]:
    messages = [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": f"Goal: {goal}\nTarget: {target}\n\nReturn a JSON array of subtasks."},
    ]
    response = chat(messages)
    content = response.get("content", "[]")
    content = re.sub(r"^```(?:json)?\s*", "", content.strip(), flags=re.MULTILINE)
    content = re.sub(r"```\s*$", "", content.strip(), flags=re.MULTILINE)
    try:
        result = json.loads(content.strip())
        return result if isinstance(result, list) else []
    except (json.JSONDecodeError, ValueError):
        return []
```

Create `src/infrastructure/agent/nodes/reasoner.py`:

```python
from src.infrastructure.agent.nodes.llm import chat
from src.infrastructure.tools.registry import to_openai_tools
from src.infrastructure.agent.state import AgentState

_SYSTEM = (
    "You are a security researcher conducting a vulnerability assessment. "
    "Use the available tools to investigate the target systematically. "
    "Always explain your reasoning before calling a tool. "
    "When you have discovered all significant vulnerabilities, call report_finding for each, "
    "then stop calling tools."
)


def reason(state: AgentState) -> dict:
    plan_str = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(state["plan"]))
    system = f"{_SYSTEM}\n\nAssessment plan:\n{plan_str}"
    messages = [{"role": "system", "content": system}] + state["messages"]
    response = chat(messages, tools=to_openai_tools())
    return {"messages": [response], "iterations": state["iterations"] + 1}
```

Create `src/infrastructure/agent/nodes/verifier.py`:

```python
import json
from src.infrastructure.agent.nodes.llm import chat

_SYSTEM = (
    "You are a security assessment verifier. "
    "Review the findings list and the original goal. "
    "Decide whether the assessment is sufficiently complete. "
    "Return ONLY valid JSON: {\"verified\": bool, \"gaps\": \"explanation if not verified, else empty string\"}"
)


def verify(findings: list[dict], goal: str) -> dict:
    messages = [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": f"Goal: {goal}\n\nFindings ({len(findings)} total):\n{json.dumps(findings, indent=2)}\n\nIs assessment complete?"},
    ]
    response = chat(messages)
    try:
        return json.loads(response.get("content", "{}"))
    except (json.JSONDecodeError, ValueError):
        return {"verified": False, "gaps": "Verifier returned non-JSON response, retrying"}
```

- [ ] **Step 5: Create graph builder**

Create `src/infrastructure/agent/build.py`:

```python
import json
from langgraph.graph import StateGraph, END
from src.infrastructure.agent.state import AgentState
from src.infrastructure.agent.routes import after_reason, after_verify
from src.infrastructure.agent.nodes import planner, reasoner, verifier
from src.infrastructure.tools import gateway
from src.infrastructure.safety.gates import AllowedToolsGate

_gate = AllowedToolsGate(allowed={"execute_command", "list_backends", "report_finding"})


def _plan_node(state: AgentState) -> dict:
    subtasks = planner.plan(state["goal"], state["target"])
    initial_msg = {"role": "user", "content": f"Target: {state['target']}\nGoal: {state['goal']}\nBegin the security assessment."}
    return {"plan": subtasks, "messages": [initial_msg]}


def _reason_node(state: AgentState) -> dict:
    return reasoner.reason(state)


def _tool_call_node(state: AgentState) -> dict:
    last_msg = state["messages"][-1]
    tool_calls = last_msg.get("tool_calls", []) or []
    tool_results: list[dict] = []
    new_findings: list[dict] = []

    for tc in tool_calls:
        fn = tc["function"]
        name = fn["name"]
        try:
            args = json.loads(fn["arguments"])
        except json.JSONDecodeError:
            args = {}
        try:
            _gate.check(name)
            if name == "execute_command":
                output = gateway.execute(args.get("command", ""), backend=args.get("backend", "kali"), timeout=args.get("timeout", 300))
            elif name == "list_backends":
                output = json.dumps(gateway.list_backends())
            elif name == "report_finding":
                new_findings.append(args)
                output = "Finding recorded."
            else:
                output = f"Unknown tool: {name}"
        except Exception as e:
            output = f"Tool execution error: {e}"
        tool_results.append({"role": "tool", "tool_call_id": tc["id"], "content": output})

    return {"messages": tool_results, "findings": new_findings}


def _verify_node(state: AgentState) -> dict:
    result = verifier.verify(state["findings"], state["goal"])
    return {"verified": result.get("verified", False)}


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("plan", _plan_node)
    g.add_node("reason", _reason_node)
    g.add_node("tool_call", _tool_call_node)
    g.add_node("verify", _verify_node)
    g.set_entry_point("plan")
    g.add_edge("plan", "reason")
    g.add_conditional_edges("reason", after_reason, {"tool_call": "tool_call", "verify": "verify"})
    g.add_edge("tool_call", "reason")
    g.add_conditional_edges("verify", after_verify, {"reason": "reason", "__end__": END})
    return g.compile()
```

- [ ] **Step 6: Create AgentRunner**

Create `src/infrastructure/agent/runner.py`:

```python
import json
from dataclasses import dataclass
from src.application.task.interfaces.persistence.task_repo import TaskRepo
from src.application.task.interfaces.persistence.task_context_repo import TaskContextRepo
from src.domain.task.value_objects.task_status import TaskStatus
from src.infrastructure.agent.build import build_graph
from src.infrastructure.log.config import get_logger
from src.settings.config import settings

log = get_logger()


@dataclass
class AgentRunner:
    task_repo: TaskRepo
    context_repo: TaskContextRepo

    async def run(self, task_id: int) -> None:
        await self.task_repo.update_status(task_id, TaskStatus("running"))
        task = await self.task_repo.get_by_id(task_id)
        if task is None:
            return

        graph = build_graph()
        state = {
            "task_id": task_id,
            "goal": task.goal,
            "target": task.target.value,
            "plan": [],
            "messages": [],
            "findings": [],
            "verified": False,
            "iterations": 0,
            "max_iterations": settings.max_iterations,
        }

        try:
            async for event in graph.astream(state):
                for node_name, output in event.items():
                    for msg in output.get("messages", []):
                        for entry in self._entries_from_message(msg):
                            await self.context_repo.save(
                                task_id=task_id,
                                type_=entry["type"],
                                message=entry["message"],
                                agent=node_name,
                            )
                    for finding in output.get("findings", []):
                        await self.context_repo.save(
                            task_id=task_id,
                            type_="finding",
                            message=json.dumps(finding, ensure_ascii=False)[:4096],
                            agent=node_name,
                        )
            await self.task_repo.update_status(task_id, TaskStatus("done"))
            log.info("task done", task_id=task_id)
        except Exception as exc:
            log.error("agent error", task_id=task_id, error=str(exc))
            await self.task_repo.update_status(task_id, TaskStatus("error"))

    def _entries_from_message(self, msg: dict) -> list[dict]:
        role = msg.get("role", "unknown")
        if role == "tool":
            return [{"type": "observation", "message": str(msg.get("content", ""))}]
        entries = []
        content = msg.get("content")
        if content:
            entries.append({"type": "thought", "message": str(content)})
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function", {})
            try:
                args = json.loads(fn.get("arguments", "{}"))
            except (TypeError, json.JSONDecodeError):
                args = {"raw": fn.get("arguments", "")}
            entries.append({
                "type": "action",
                "message": json.dumps({"tool_call_id": tc.get("id"), "tool": fn.get("name"), "arguments": args}, ensure_ascii=False),
            })
        if not entries:
            entries.append({"type": "thought", "message": ""})
        return entries
```

- [ ] **Step 7: Write + run graph routes test**

Create `tests/infrastructure/test_graph_routes.py`:

```python
from src.infrastructure.agent.routes import after_reason, after_verify


def _state(iterations=0, max_iterations=10, verified=False, tool_calls=None):
    msgs = []
    if tool_calls is not None:
        msgs = [{"tool_calls": tool_calls}]
    return {
        "iterations": iterations,
        "max_iterations": max_iterations,
        "verified": verified,
        "messages": msgs,
    }


def test_after_reason_goes_to_tool_call_when_tool_calls_present():
    state = _state(tool_calls=[{"id": "c1"}])
    assert after_reason(state) == "tool_call"


def test_after_reason_goes_to_verify_when_no_tool_calls():
    state = _state(tool_calls=[])
    assert after_reason(state) == "verify"


def test_after_reason_goes_to_verify_at_max_iterations():
    state = _state(iterations=10, max_iterations=10, tool_calls=[{"id": "c1"}])
    assert after_reason(state) == "verify"


def test_after_verify_ends_when_verified():
    assert after_verify(_state(verified=True)) == "__end__"


def test_after_verify_ends_at_max_iterations():
    assert after_verify(_state(iterations=10, max_iterations=10)) == "__end__"


def test_after_verify_returns_to_reason():
    assert after_verify(_state(verified=False, iterations=3)) == "reason"
```

```bash
python -m pytest tests/infrastructure/test_graph_routes.py -v
```

Expected: 6 tests PASS.

- [ ] **Step 8: Commit**

```bash
git add src/infrastructure/agent/ tests/infrastructure/test_graph_routes.py
git commit -m "feat: infrastructure agent (LangGraph nodes, graph builder, AgentRunner)"
```

---

## Task 11: Infrastructure — DI container (Punq)

**Files:**
- Create: `src/infrastructure/init.py`

- [ ] **Step 1: Create AsyncTaskQueue**

Create `src/infrastructure/task_queue.py`:

```python
import asyncio
from dataclasses import dataclass, field


@dataclass
class AsyncTaskQueue:
    _queue: asyncio.Queue = field(default_factory=asyncio.Queue, init=False)

    async def enqueue(self, task_id: int) -> None:
        self._queue.put_nowait(task_id)

    async def dequeue(self) -> int:
        return await self._queue.get()

    def task_done(self) -> None:
        self._queue.task_done()
```

- [ ] **Step 2: Create DI container**

Create `src/infrastructure/init.py`:

```python
from functools import lru_cache
from punq import Container, Scope
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.application.task.commands.create_task import CreateTaskCommand, CreateTaskCommandHandler
from src.application.task.commands.run_agent import RunAgentCommand, RunAgentCommandHandler
from src.application.task.commands.update_task_status import UpdateTaskStatusCommand, UpdateTaskStatusCommandHandler
from src.application.task.queries.get_task import GetTaskQuery, GetTaskQueryHandler
from src.application.task.queries.get_task_context import GetTaskContextQuery, GetTaskContextQueryHandler
from src.infrastructure.agent.runner import AgentRunner
from src.infrastructure.mediator.base import Mediator
from src.infrastructure.persistence.db.repositories.task_repo import SqlAlchemyTaskRepo
from src.infrastructure.persistence.db.repositories.context_repo import SqlAlchemyContextRepo
from src.infrastructure.persistence.db.session import make_session_factory
from src.infrastructure.task_queue import AsyncTaskQueue
from src.settings.config import settings


def init_container(session_factory: async_sessionmaker | None = None) -> Container:
    container = Container()
    factory = session_factory or make_session_factory()

    queue = AsyncTaskQueue()
    container.register(AsyncTaskQueue, instance=queue)

    def make_task_repo() -> SqlAlchemyTaskRepo:
        return SqlAlchemyTaskRepo(factory())  # type: ignore[arg-type]

    def make_context_repo() -> SqlAlchemyContextRepo:
        return SqlAlchemyContextRepo(factory())  # type: ignore[arg-type]

    def make_agent_runner() -> AgentRunner:
        return AgentRunner(task_repo=make_task_repo(), context_repo=make_context_repo())

    mediator = Mediator()
    mediator.register_command(
        CreateTaskCommand,
        CreateTaskCommandHandler(
            task_repo=make_task_repo(),
            task_queue=queue,
            allowed_targets=settings.allowed_targets_list,
        ),
    )
    mediator.register_command(
        RunAgentCommand,
        RunAgentCommandHandler(agent_runner=make_agent_runner()),
    )
    mediator.register_command(
        UpdateTaskStatusCommand,
        UpdateTaskStatusCommandHandler(task_repo=make_task_repo()),
    )
    mediator.register_query(GetTaskQuery, GetTaskQueryHandler(task_repo=make_task_repo()))
    mediator.register_query(
        GetTaskContextQuery,
        GetTaskContextQueryHandler(context_repo=make_context_repo()),
    )

    container.register(Mediator, instance=mediator)
    return container


@lru_cache(maxsize=1)
def get_container() -> Container:
    return init_container()


def resolve_mediator() -> Mediator:
    return get_container().resolve(Mediator)  # type: ignore[return-value]
```

- [ ] **Step 3: Verify import**

```bash
python -c "from src.infrastructure.init import get_container, resolve_mediator; print('OK')"
```

Expected: `OK`

- [ ] **Step 4: Commit**

```bash
git add src/infrastructure/init.py src/infrastructure/task_queue.py
git commit -m "feat: Punq DI container wiring all layers together"
```

---

## Task 12: Presentation layer — FastAPI controllers + lifespan

**Files:**
- Create: `src/presentation/` tree

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p src/presentation/api/controllers/task
touch src/presentation/__init__.py src/presentation/api/__init__.py
touch src/presentation/api/controllers/__init__.py src/presentation/api/controllers/task/__init__.py
```

- [ ] **Step 2: Create Pydantic schemas**

Create `src/presentation/api/controllers/task/schemas.py`:

```python
from pydantic import BaseModel


class TaskCreateRequest(BaseModel):
    goal: str
    target: str


class TaskCreateResponse(BaseModel):
    task_id: int


class TaskStatusResponse(BaseModel):
    task_id: int
    goal: str
    target: str
    status: str
    findings: list[dict]
```

- [ ] **Step 3: Create exception handler**

Create `src/presentation/api/controllers/exceptions.py`:

```python
from fastapi import Request
from fastapi.responses import JSONResponse
from src.domain.task.exceptions import ScopeViolation, TaskNotFound


async def scope_violation_handler(request: Request, exc: ScopeViolation) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


async def task_not_found_handler(request: Request, exc: TaskNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})
```

- [ ] **Step 4: Create task handlers**

Create `src/presentation/api/controllers/task/handlers.py`:

```python
from fastapi import APIRouter
from src.application.task.commands.create_task import CreateTaskCommand
from src.application.task.queries.get_task import GetTaskQuery
from src.application.task.queries.get_task_context import GetTaskContextQuery
from src.infrastructure.init import resolve_mediator
from src.presentation.api.controllers.task.schemas import TaskCreateRequest, TaskCreateResponse, TaskStatusResponse

router = APIRouter()


@router.post("/task", response_model=TaskCreateResponse)
async def post_task(req: TaskCreateRequest):
    mediator = resolve_mediator()
    result = await mediator.handle_command(CreateTaskCommand(goal=req.goal, target=req.target))
    return TaskCreateResponse(task_id=result.id)


@router.get("/task/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: int):
    mediator = resolve_mediator()
    task_dto = await mediator.handle_query(GetTaskQuery(task_id=task_id))
    ctx = await mediator.handle_query(GetTaskContextQuery(task_id=task_id))
    findings = [{"type": e.type, "message": e.message, "agent": e.agent} for e in ctx if e.type == "finding"]
    return TaskStatusResponse(
        task_id=task_dto.id,
        goal=task_dto.goal,
        target=task_dto.target,
        status=task_dto.status,
        findings=findings,
    )


@router.get("/task/{task_id}/context")
async def get_task_context(task_id: int):
    mediator = resolve_mediator()
    await mediator.handle_query(GetTaskQuery(task_id=task_id))  # raises TaskNotFound if missing
    entries = await mediator.handle_query(GetTaskContextQuery(task_id=task_id))
    return [{"id": e.id, "task_id": e.task_id, "type": e.type, "message": e.message, "agent": e.agent, "timestamp": e.timestamp} for e in entries]
```

- [ ] **Step 5: Create lifespan**

Create `src/presentation/api/lifespan.py`:

```python
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine
from src.infrastructure.persistence.db.models.base import Base
from src.infrastructure.persistence.db.session import make_engine
from src.infrastructure.init import get_container, resolve_mediator
from src.infrastructure.task_queue import AsyncTaskQueue
from src.application.task.commands.run_agent import RunAgentCommand
from src.infrastructure.log.config import configure_logging, get_logger
from src.settings.config import settings

configure_logging()
log = get_logger()


async def _worker_loop(mediator, queue: AsyncTaskQueue) -> None:
    while True:
        task_id = await queue.dequeue()
        try:
            await mediator.handle_command(RunAgentCommand(task_id=task_id))
        except Exception as exc:
            log.error("worker error", task_id=task_id, error=str(exc))
        finally:
            queue.task_done()


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = make_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()

    container = get_container()
    queue = container.resolve(AsyncTaskQueue)
    mediator = resolve_mediator()

    worker = asyncio.create_task(_worker_loop(mediator, queue))
    log.info("verilab started", db=settings.db_path, model=settings.llm_model)
    yield
    worker.cancel()
```

- [ ] **Step 6: Create main app + __main__**

Create `src/presentation/api/main.py`:

```python
from fastapi import FastAPI
from src.presentation.api.lifespan import lifespan
from src.presentation.api.controllers.task.handlers import router as task_router
from src.presentation.api.controllers.exceptions import scope_violation_handler, task_not_found_handler
from src.domain.task.exceptions import ScopeViolation, TaskNotFound


def create_app() -> FastAPI:
    app = FastAPI(title="Verilab", lifespan=lifespan)
    app.add_exception_handler(ScopeViolation, scope_violation_handler)
    app.add_exception_handler(TaskNotFound, task_not_found_handler)
    app.include_router(task_router)
    return app


app = create_app()
```

Create `src/presentation/api/__main__.py`:

```python
import uvicorn

if __name__ == "__main__":
    uvicorn.run("src.presentation.api.main:app", host="0.0.0.0", port=8000, reload=False)
```

- [ ] **Step 7: Write + run presentation tests**

Create `tests/presentation/__init__.py` (empty, also `mkdir tests/presentation`).

Create `tests/presentation/test_api.py`:

```python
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
```

```bash
python -m pytest tests/presentation/ -v
```

Expected: 4 tests PASS.

- [ ] **Step 8: Commit**

```bash
git add src/presentation/ tests/presentation/
git commit -m "feat: presentation layer — FastAPI controllers, lifespan, exception handlers"
```

---

## Task 13: Run all new tests together

- [ ] **Step 1: Run the full new test suite**

```bash
python -m pytest tests/domain/ tests/application/ tests/infrastructure/ tests/presentation/ -v
```

Expected: all tests PASS. If any fail, fix before proceeding.

- [ ] **Step 2: Verify app starts**

```bash
python -m src.presentation.api.__main__ &
sleep 2
curl -s http://127.0.0.1:8000/task/9999
kill %1
```

Expected: `{"detail": "Task 9999 not found"}` with HTTP 404.

---

## Task 14: Delete old code + migrate old tests

- [ ] **Step 1: Remove old source modules**

```bash
git rm -r src/api.py src/core/ src/agent/ src/graph/ src/safety/ src/tools/ src/memory/ src/__main__.py src/__init__.py
```

- [ ] **Step 2: Remove old tests**

```bash
git rm tests/test_api.py tests/test_config.py tests/test_db.py tests/test_gates.py tests/test_gateway.py tests/test_planner.py tests/test_reasoner.py tests/test_registry.py tests/test_routes.py tests/test_scope_guard.py tests/test_verifier.py
```

- [ ] **Step 3: Update pyproject.toml entry point**

In `pyproject.toml`, the `[tool.hatch.build.targets.wheel]` section currently points to `src`. Verify the `testpaths` still makes sense:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

No change needed — `testpaths = ["tests"]` covers the new layout.

- [ ] **Step 4: Run full test suite**

```bash
python -m pytest tests/ -v
```

Expected: all tests PASS, no references to deleted modules.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "refactor: remove old flat-module code, keep only Clean Architecture layout"
```

---

## Task 15: Update __main__ entry point + DOCS.md

- [ ] **Step 1: Update launch command**

The old `python -m src` ran `src/__main__.py`. Now the entry point is `src/presentation/api/__main__.py`.

Update `DOCS.md` — find the "Запуск API" section and change:

```
python -m src
```
to:
```
python -m src.presentation.api
```

- [ ] **Step 2: Smoke test with real startup**

```bash
python -m src.presentation.api &
sleep 2
curl -s http://127.0.0.1:8000/task/1
kill %1
```

Expected: `{"detail": "Task 1 not found"}` — confirms the full stack initialised.

- [ ] **Step 3: Final full test run**

```bash
python -m pytest tests/ -v --tb=short
```

Expected: all tests PASS, zero failures.

- [ ] **Step 4: Commit**

```bash
git add DOCS.md
git commit -m "docs: update launch command to src.presentation.api"
```

---

## Self-Review Checklist

**Spec coverage:**
- [x] Domain layer (Tasks 2–4)
- [x] Application commands + queries (Tasks 5–6)
- [x] Settings moved to `src/settings/` (Task 1)
- [x] Infrastructure: logging, safety, tools, memory (Task 7)
- [x] SQLAlchemy models + Alembic (Task 8)
- [x] Mediator (Task 9)
- [x] LangGraph in `infrastructure/agent/` (Task 10)
- [x] AgentRunner triggered via RunAgentCommand (Task 10)
- [x] Punq DI container (Task 11)
- [x] AsyncTaskQueue implementing TaskQueue protocol (Task 11)
- [x] Presentation layer controllers (Task 12)
- [x] Exception handlers for ScopeViolation → 400, TaskNotFound → 404 (Task 12)
- [x] Worker loop in lifespan (Task 12)
- [x] Old code deleted (Task 14)
- [x] All original API endpoints preserved (Tasks 12, 15)
- [x] SQLite path unchanged (Task 8 + session.py)
- [x] uv/pyproject.toml preserved (Task 1)

**Type consistency:**
- `TaskDTO` defined in Task 5, used in Tasks 6, 12 ✓
- `ContextEntryDTO` defined in Task 5, used in Tasks 6, 10, 12 ✓
- `SqlAlchemyTaskRepo.create()` returns `Task`, used in Task 6 tests ✓
- `AsyncTaskQueue.enqueue/dequeue/task_done` defined in Task 11, used in Task 12 ✓
- `AgentRunner` Protocol in Task 6, concrete class in Task 10 ✓
- `Mediator.register_command/register_query/handle_command/handle_query` consistent across Tasks 9, 11, 12 ✓
