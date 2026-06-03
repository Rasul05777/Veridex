import time
from dataclasses import dataclass
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.task.entities.task import Task
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus
from src.infrastructure.persistence.db.models.task_model import TaskModel


@dataclass
class SqlAlchemyTaskRepo:
    session: AsyncSession

    async def create(self, goal: str, target: str) -> Task:
        model = TaskModel(goal=goal, target=target, status="queued", created_at=datetime.now(timezone.utc))
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, task_id: int) -> Task | None:
        result = await self.session.execute(select(TaskModel).where(TaskModel.id == task_id))
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def update_status(self, task_id: int, status: TaskStatus) -> None:
        result = await self.session.execute(select(TaskModel).where(TaskModel.id == task_id))
        model = result.scalar_one_or_none()
        if model:
            model.status = status.value
            await self.session.commit()

    def _to_domain(self, model: TaskModel) -> Task:
        task = object.__new__(Task)
        task.id = model.id
        task.goal = model.goal
        task.target = Target(model.target)
        task.status = TaskStatus(model.status)
        task.created_at = model.created_at
        task._events = []
        return task
