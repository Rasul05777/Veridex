from functools import lru_cache
from punq import Container
from sqlalchemy.ext.asyncio import async_sessionmaker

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
