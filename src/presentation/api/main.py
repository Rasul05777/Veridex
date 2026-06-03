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
