# Design: Clean Architecture Refactor of Veridex (Verilab)

**Date:** 2026-06-03  
**Branch:** refactor  
**Reference template:** https://github.com/ibash2/base-template.git

---

## Overview

Refactor the Verilab security-assessment AI-agent from a flat module structure to Clean Architecture + DDD + CQRS + Mediator pattern, following the practices in `ibash2/base-template`.

The agent functionality (LangGraph graph, tools, Docker gateway, safety) is fully preserved. The restructuring concerns how the code is organised, injected, and tested — not what it does.

---

## Decisions

| Question | Decision |
|---|---|
| Depth | Full migration (domain/application/infrastructure/presentation) |
| Database | Keep SQLite, replace raw aiosqlite queries with SQLAlchemy 2.0 async + aiosqlite driver + Alembic |
| LangGraph placement | `infrastructure/agent/` — triggered via `RunAgentCommand` |
| Package manager | Keep `uv` + `pyproject.toml`, do NOT switch to Poetry |

---

## Directory Structure

```
src/
├── domain/
│   ├── common/
│   │   ├── entities/        # Entity, AggregateRoot base classes
│   │   ├── events/          # base Event dataclass
│   │   ├── exceptions/      # DomainException base
│   │   └── value_objects/   # base ValueObject
│   └── task/
│       ├── entities/        # Task (AggregateRoot)
│       ├── value_objects/   # Target, TaskStatus, Finding
│       ├── events/          # TaskCreated, TaskCompleted, FindingReported
│       └── exceptions.py    # ScopeViolation, TaskNotFound
│
├── application/
│   ├── common/              # Command, Query, Event, CommandHandler, QueryHandler, UoW interface
│   └── task/
│       ├── commands/        # CreateTaskCommand, RunAgentCommand, UpdateTaskStatusCommand
│       ├── queries/         # GetTaskQuery, GetTaskContextQuery
│       ├── dto/             # TaskDTO, ContextEntryDTO
│       └── interfaces/
│           └── persistence/ # TaskRepo (Protocol), TaskContextRepo (Protocol)
│
├── infrastructure/
│   ├── agent/               # LangGraph: build.py, state.py, routes.py, AgentRunner
│   │   └── nodes/           # planner.py, reasoner.py, verifier.py
│   ├── log/                 # structlog config (from existing core/logging.py)
│   ├── mediator/            # Mediator, CommandMediator, QueryMediator, EventMediator
│   ├── persistence/
│   │   └── db/
│   │       ├── models/      # SQLAlchemy ORM: TaskModel, ContextEntryModel
│   │       ├── repositories/# SqlAlchemyTaskRepo, SqlAlchemyContextRepo
│   │       ├── migrations/  # Alembic env.py + versions/
│   │       └── uow.py       # SQLAlchemy Unit of Work
│   ├── safety/              # gates.py, scope_guard.py (unchanged logic)
│   ├── tools/               # gateway.py, registry.py (unchanged logic)
│   ├── memory/              # short_term.py (unchanged logic)
│   └── init.py              # Punq DI container — registers all dependencies
│
├── presentation/
│   └── api/
│       ├── controllers/
│       │   └── task/        # handlers.py, schemas.py
│       ├── main.py          # FastAPI app factory
│       ├── lifespan.py      # startup/shutdown: DI init, worker loop, DB
│       └── __main__.py
│
└── settings/
    └── config.py            # Settings (moved from src/core/config.py)
```

---

## Layer Contracts

### Domain Layer

**`Task` aggregate root:**
```python
@dataclass
class Task(AggregateRoot):
    id: int
    goal: str
    target: Target
    status: TaskStatus
    created_at: datetime

    def mark_running(self) -> None: ...
    def mark_done(self) -> None: ...
    def mark_error(self) -> None: ...
```

**Value Objects (all immutable frozen dataclasses):**
- `Target(value: str)` — wraps target URL, exposes `validate(allowed: list[str]) -> None` which raises `ScopeViolation`
- `TaskStatus(value: str)` — typed wrapper around `queued | running | done | error`
- `Finding(severity, title, description, tool)` — immutable record

**Domain Events:** `TaskCreated`, `TaskCompleted`, `FindingReported`

**ContextEntry is NOT a domain object.** Thought/action/observation traces are an infrastructure concern and live only in `infrastructure/persistence/`.

### Application Layer

**Commands:**

| Command | Handler responsibility |
|---|---|
| `CreateTaskCommand(goal, target)` | Instantiate `Target`, call `validate()`, create `Task`, persist via `TaskRepo`, call `TaskQueue.enqueue(task_id)` |
| `RunAgentCommand(task_id)` | Delegate to `AgentRunner.run(task_id)` |
| `UpdateTaskStatusCommand(task_id, status)` | Update status in repo |

**Queries:**

| Query | Returns |
|---|---|
| `GetTaskQuery(task_id)` | `TaskDTO` |
| `GetTaskContextQuery(task_id)` | `list[ContextEntryDTO]` |

**Repository interfaces (Protocols in application layer):**
```python
class TaskRepo(Protocol):
    async def create(self, task: Task) -> Task: ...
    async def get_by_id(self, id: int) -> Task | None: ...
    async def update_status(self, id: int, status: TaskStatus) -> None: ...

class TaskContextRepo(Protocol):
    async def save(self, task_id: int, type_: str, message: str, agent: str) -> None: ...
    async def get_by_task(self, task_id: int) -> list[ContextEntryDTO]: ...
```

`ContextEntryDTO` is a plain frozen dataclass in `application/task/dto/` — not a domain object, just a data carrier.

**Task queue interface (in application/common):**
```python
class TaskQueue(Protocol):
    async def enqueue(self, task_id: int) -> None: ...
```
`CreateTaskCommandHandler` depends on `TaskQueue` (not `asyncio.Queue`). The `asyncio.Queue`-backed implementation is registered in the DI container during lifespan setup. This keeps Application layer independent of the presentation/asyncio infrastructure.

### Infrastructure Layer

**`infrastructure/agent/AgentRunner`:**
- Receives `TaskRepo`, `TaskContextRepo` via DI
- Calls `update_status(running)`, streams LangGraph graph, saves context entries, calls `update_status(done|error)`
- LangGraph nodes (`planner`, `reasoner`, `verifier`) receive `llm` and `tool_gateway` via constructor injection

**`infrastructure/persistence/db/`:**
- SQLAlchemy 2.0 async with `aiosqlite` driver
- `TaskModel` and `ContextEntryModel` ORM models
- Alembic for schema migrations (replaces `init_db()` runtime table creation)
- `SQLAlchemyTaskRepo` and `SQLAlchemyContextRepo` implement the application-layer Protocols

**`infrastructure/init.py` — Punq DI container:**
```python
container.register(Settings, instance=Settings())
container.register(TaskRepo, SqlAlchemyTaskRepo)
container.register(TaskContextRepo, SqlAlchemyContextRepo)
container.register(AgentRunner, AgentRunner)
# Mediator with commands and queries registered
container.register(Mediator, instance=mediator)
```

**`infrastructure/safety/`:** `ScopeGuard` logic stays as a service function; `Target.validate()` calls it.

**`infrastructure/tools/`:** `gateway.py` and `registry.py` unchanged in logic; nodes access gateway via DI.

### Presentation Layer

**FastAPI controllers call Mediator:**
```python
@router.post("/task")
async def post_task(req: TaskCreateSchema, mediator: Mediator = Depends(resolve_mediator)):
    result = await mediator.handle_command(CreateTaskCommand(goal=req.goal, target=req.target))
    return {"task_id": result.id}
```

**Worker loop in `lifespan.py`:**
```python
async def _worker_loop(mediator: Mediator, queue: asyncio.Queue) -> None:
    while True:
        task_id = await queue.get()
        await mediator.handle_command(RunAgentCommand(task_id=task_id))
        queue.task_done()
```

---

## Data Flow

```
Client POST /task
  → presentation: TaskCreateSchema validated
  → Mediator.handle_command(CreateTaskCommand)
  → CreateTaskCommandHandler: Target.validate() → TaskRepo.create() → queue.put()
  → return TaskDTO

Worker loop
  → queue.get() → Mediator.handle_command(RunAgentCommand)
  → RunAgentCommandHandler → AgentRunner.run(task_id)
  → AgentRunner: update_status(running) → LangGraph.astream() → save context → update_status(done)

Client GET /task/{id}
  → Mediator.handle_query(GetTaskQuery) → TaskRepo.get_by_id() → TaskDTO

Client GET /task/{id}/context
  → Mediator.handle_query(GetTaskContextQuery) → TaskContextRepo.get_by_task() → list[ContextEntryDTO]
```

---

## Error Handling

- `ScopeViolation` (domain) → caught in `CreateTaskCommandHandler` → re-raised, mapped to HTTP 400 in presentation exception handler
- `TaskNotFound` (domain) → mapped to HTTP 404
- LangGraph/agent errors → caught in `AgentRunner`, calls `UpdateTaskStatusCommand(error)`, logged via structlog
- All unhandled exceptions in worker loop → `UpdateTaskStatusCommand(error)` + log

---

## Tests

```
tests/
├── domain/
│   ├── test_task.py          # Task entity state transitions
│   ├── test_target.py        # Target.validate() — scope violations
│   └── test_finding.py       # Finding immutability
├── application/
│   ├── test_create_task.py   # CreateTaskCommandHandler with mock TaskRepo
│   ├── test_get_task.py      # GetTaskQueryHandler with mock TaskRepo
│   └── test_run_agent.py     # RunAgentCommandHandler with mock AgentRunner
└── infrastructure/
    ├── test_gateway.py       # Docker gateway (existing, move here)
    ├── test_repositories.py  # SQLAlchemy repos with in-memory SQLite
    └── test_graph_routes.py  # LangGraph routes (existing, move here)
```

Existing `tests/` directory tests are reorganised to match new structure. All previously passing tests must still pass.

---

## Dependencies to Add (pyproject.toml)

```toml
sqlalchemy = {extras = ["asyncio"], version = "^2.0"}
aiosqlite = "^0.20"
alembic = "^1.13"
punq = "^0.6"
orjson = "^3.10"
```

Dependencies to remove: direct `aiosqlite` usage in `core/db.py` (replaced by SQLAlchemy).

---

## Migration Strategy (Order of Work)

1. **Domain layer** — entities, value objects, events, exceptions
2. **Application layer** — interfaces, commands, queries, DTOs, handlers (with mock repos in tests)
3. **Infrastructure persistence** — SQLAlchemy models, repos, Alembic migration
4. **Infrastructure agent** — move LangGraph graph into `infrastructure/agent/`, create `AgentRunner`
5. **Infrastructure DI** — Punq container in `init.py`
6. **Presentation** — rewrite `api.py` as `presentation/api/` controllers + lifespan
7. **Settings** — move `core/config.py` to `settings/config.py`
8. **Cleanup** — delete `src/api.py`, `src/core/`, reorganise tests
9. **Verification** — run full test suite, verify all pass

---

## Constraints

- All existing API endpoints (`POST /task`, `GET /task/{id}`, `GET /task/{id}/context`) must work identically after refactoring.
- Docker gateway and labs (Kali, Nmap, etc.) are unchanged.
- `pyproject.toml` keeps `uv` as package manager — no switch to Poetry.
- SQLite data file path (`data/verilab.db`) remains the same.
- No new features are added during this refactoring.
