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
