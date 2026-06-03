from fastapi import Request
from fastapi.responses import JSONResponse
from src.domain.task.exceptions import ScopeViolation, TaskNotFound


async def scope_violation_handler(request: Request, exc: ScopeViolation) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


async def task_not_found_handler(request: Request, exc: TaskNotFound) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})
