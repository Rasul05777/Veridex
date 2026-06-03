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
