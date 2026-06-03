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
