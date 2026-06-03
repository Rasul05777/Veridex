from typing import Protocol
from src.application.task.dto.task_dto import ContextEntryDTO


class TaskContextRepo(Protocol):
    async def save(self, task_id: int, type_: str, message: str, agent: str) -> None: ...
    async def get_by_task(self, task_id: int) -> list[ContextEntryDTO]: ...
