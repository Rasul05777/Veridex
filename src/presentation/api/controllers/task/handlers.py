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
