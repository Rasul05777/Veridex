import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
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
