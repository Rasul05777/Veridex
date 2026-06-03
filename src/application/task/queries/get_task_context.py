from dataclasses import dataclass
from src.application.common.query import Query, QueryHandler
from src.application.task.dto.task_dto import ContextEntryDTO
from src.application.task.interfaces.persistence.task_context_repo import TaskContextRepo


@dataclass(frozen=True)
class GetTaskContextQuery(Query):
    task_id: int


@dataclass
class GetTaskContextQueryHandler(QueryHandler):
    context_repo: TaskContextRepo

    async def handle(self, query: GetTaskContextQuery) -> list[ContextEntryDTO]:
        return await self.context_repo.get_by_task(query.task_id)
